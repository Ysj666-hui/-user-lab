$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Net.Http

$base = 'http://localhost:8080/api/users'
$origin = 'http://localhost:5173'
$client = New-Object System.Net.Http.HttpClient
$script:results = @()

function HeaderValue($resp, $name) {
    try { return ($resp.Headers.GetValues($name) -join ',') } catch { return $null }
}

function Send($method, $url, $body, $headers) {
    $req = New-Object System.Net.Http.HttpRequestMessage((New-Object System.Net.Http.HttpMethod($method)), $url)
    if ($headers) {
        foreach ($k in $headers.Keys) { [void]$req.Headers.TryAddWithoutValidation($k, [string]$headers[$k]) }
    }
    if ($null -ne $body) {
        $req.Content = New-Object System.Net.Http.StringContent($body, [System.Text.Encoding]::UTF8, 'application/json')
    }
    $resp = $client.SendAsync($req).Result
    $text = $resp.Content.ReadAsStringAsync().Result
    $result = [pscustomobject]@{
        Status = [int]$resp.StatusCode
        Body = $text
        AllowOrigin = HeaderValue $resp 'Access-Control-Allow-Origin'
        AllowMethods = HeaderValue $resp 'Access-Control-Allow-Methods'
        Location = HeaderValue $resp 'Location'
    }
    $resp.Dispose()
    $req.Dispose()
    return $result
}

function Check($name, $cond, $detail) {
    $script:results += [pscustomobject]@{ Check = $name; Pass = [bool]$cond; Detail = $detail }
    $tag = if ($cond) { 'PASS' } else { 'FAIL' }
    Write-Output ("[{0}] {1} - {2}" -f $tag, $name, $detail)
}

# 1. CORS
$r = Send 'OPTIONS' $base $null @{
    Origin = $origin
    'Access-Control-Request-Method' = 'POST'
    'Access-Control-Request-Headers' = 'content-type'
}
Check 'CORS preflight 200' ($r.Status -eq 200) ("status=" + $r.Status)
Check 'CORS allow origin' ($r.AllowOrigin -eq $origin) ("ACAO=" + $r.AllowOrigin)
Check 'CORS allow methods' ($r.AllowMethods -match 'POST' -and $r.AllowMethods -match 'PUT' -and $r.AllowMethods -match 'DELETE') ("methods=" + $r.AllowMethods)

$r = Send 'OPTIONS' $base $null @{
    Origin = 'http://127.0.0.1:5173'
    'Access-Control-Request-Method' = 'POST'
}
Check 'CORS rejects 127.0.0.1' ($r.Status -ge 400 -and -not $r.AllowOrigin) ("status=" + $r.Status + " ACAO=" + $r.AllowOrigin)

# 2. CRUD
$createBody = '{"name":"实验二测试用户","email":"exp2@example.com"}'
$r = Send 'POST' $base $createBody @{ Origin = $origin }
$created = $null
try { $created = $r.Body | ConvertFrom-Json } catch { }
Check 'POST 201' ($r.Status -eq 201) ("status=" + $r.Status + " body=" + $r.Body)
Check 'POST returns generated id' ($created -and $created.id -gt 0) ("id=" + $created.id)
Check 'POST CORS header' ($r.AllowOrigin -eq $origin) ("ACAO=" + $r.AllowOrigin)
Check 'POST Location header' ($r.Location -match '/api/users/\d+') ("Location=" + $r.Location)
$id = $created.id

$r = Send 'GET' $base $null $null
$list = $r.Body | ConvertFrom-Json
Check 'GET list 200' ($r.Status -eq 200) ("status=" + $r.Status)
Check 'GET list contains new user' (@($list | Where-Object { $_.id -eq $id }).Count -eq 1) ("id=" + $id)

$r = Send 'GET' ($base + '/' + $id) $null $null
Check 'GET one 200' ($r.Status -eq 200) ("status=" + $r.Status + " body=" + $r.Body)

$updateBody = '{"name":"实验二测试用户-已修改","email":"exp2-updated@example.com"}'
$r = Send 'PUT' ($base + '/' + $id) $updateBody $null
$updated = $r.Body | ConvertFrom-Json
Check 'PUT 200' ($r.Status -eq 200) ("status=" + $r.Status)
Check 'PUT persisted new values' ($updated.name -eq '实验二测试用户-已修改' -and $updated.email -eq 'exp2-updated@example.com') ("name=" + $updated.name + " email=" + $updated.email)

$r = Send 'GET' ($base + '/' + $id) $null $null
$afterUpdate = $r.Body | ConvertFrom-Json
Check 'GET after PUT reflects update' ($afterUpdate.name -eq '实验二测试用户-已修改') ("name=" + $afterUpdate.name)

# 3. Validation and not found
$r = Send 'POST' $base '{"name":"Bad","email":"not-an-email"}' $null
Check 'invalid email 400' ($r.Status -eq 400) ("status=" + $r.Status)

$r = Send 'POST' $base '{"name":"","email":"x@example.com"}' $null
Check 'blank name 400' ($r.Status -eq 400) ("status=" + $r.Status)

$r = Send 'GET' ($base + '/999999') $null $null
Check 'missing user GET 404' ($r.Status -eq 404) ("status=" + $r.Status)

$r = Send 'PUT' ($base + '/999999') '{"name":"Nobody","email":"nobody@example.com"}' $null
Check 'missing user PUT 404' ($r.Status -eq 404) ("status=" + $r.Status)

# 4. Delete
$r = Send 'DELETE' ($base + '/' + $id) $null $null
Check 'DELETE 204' ($r.Status -eq 204) ("status=" + $r.Status)
$r = Send 'GET' ($base + '/' + $id) $null $null
Check 'deleted user GET 404' ($r.Status -eq 404) ("status=" + $r.Status)
$r = Send 'DELETE' ($base + '/' + $id) $null $null
Check 'deleted user DELETE 404' ($r.Status -eq 404) ("status=" + $r.Status)

# 5. OpenAPI
$r = Send 'GET' 'http://localhost:8080/v3/api-docs' $null $null
$doc = $r.Body | ConvertFrom-Json
Check 'OpenAPI 200' ($r.Status -eq 200) ("status=" + $r.Status)
Check 'OpenAPI has /api/users' ($null -ne $doc.paths.'/api/users') ("paths=" + (($doc.paths.PSObject.Properties | ForEach-Object { $_.Name }) -join ','))
Check 'OpenAPI has /api/users/{id}' ($null -ne $doc.paths.'/api/users/{id}') ("paths=" + (($doc.paths.PSObject.Properties | ForEach-Object { $_.Name }) -join ','))
$postCodes = ($doc.paths.'/api/users'.post.responses.PSObject.Properties | ForEach-Object { $_.Name }) -join ','
$idCodes = ($doc.paths.'/api/users/{id}'.get.responses.PSObject.Properties | ForEach-Object { $_.Name }) -join ','
$deleteCodes = ($doc.paths.'/api/users/{id}'.delete.responses.PSObject.Properties | ForEach-Object { $_.Name }) -join ','
Check 'OpenAPI POST 201/400' ($postCodes -match '201' -and $postCodes -match '400') ("responses=" + $postCodes)
Check 'OpenAPI GET id 200/404' ($idCodes -match '200' -and $idCodes -match '404') ("responses=" + $idCodes)
Check 'OpenAPI DELETE 204/404' ($deleteCodes -match '204' -and $deleteCodes -match '404') ("responses=" + $deleteCodes)
Check 'OpenAPI schema User' ($null -ne $doc.components.schemas.User) ("schemas=" + (($doc.components.schemas.PSObject.Properties | ForEach-Object { $_.Name }) -join ','))

$r = Send 'GET' 'http://localhost:8080/swagger-ui/index.html' $null $null
Check 'Swagger UI 200' ($r.Status -eq 200 -and $r.Body -match 'Swagger UI') ("status=" + $r.Status)

Write-Output '--- SUMMARY ---'
$script:results | Format-Table -AutoSize
$passed = @($script:results | Where-Object { $_.Pass }).Count
Write-Output ("RESULT {0}/{1} PASS" -f $passed, $script:results.Count)
if ($passed -ne $script:results.Count) { exit 1 }
