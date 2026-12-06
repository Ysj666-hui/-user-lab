# 实验一 CRUD 自动验证脚本
# 用法：先启动后端，再在 PowerShell 中执行：
#   .\scripts\verify-crud.ps1
# 可传入其他地址： .\scripts\verify-crud.ps1 -BaseUrl 'http://localhost:8080/api/users'

param(
    [string]$BaseUrl = 'http://localhost:8080/api/users'
)

$ErrorActionPreference = 'Stop'
$script:failures = 0

function Invoke-Api {
    param(
        [string]$Method,
        [string]$Uri,
        [object]$Body
    )

    $params = @{
        Method         = $Method
        Uri            = $Uri
        UseBasicParsing = $true
        ErrorAction    = 'Stop'
    }
    if ($null -ne $Body) {
        $params.ContentType = 'application/json; charset=utf-8'
        $params.Body = ($Body | ConvertTo-Json -Compress)
    }

    try {
        $response = Invoke-WebRequest @params
        return [pscustomobject]@{
            Status  = [int]$response.StatusCode
            Content = [string]$response.Content
        }
    }
    catch {
        $response = $_.Exception.Response
        if ($null -eq $response) { throw }
        $status = [int]$response.StatusCode
        $content = ''
        try {
            $reader = New-Object System.IO.StreamReader($response.GetResponseStream())
            $content = $reader.ReadToEnd()
            $reader.Dispose()
        }
        catch { }
        return [pscustomobject]@{ Status = $status; Content = $content }
    }
}

function Assert-Status {
    param(
        [string]$Name,
        [object]$Result,
        [int]$Expected
    )
    if ($Result.Status -eq $Expected) {
        Write-Host ("[PASS] {0,-28} HTTP {1}" -f $Name, $Result.Status) -ForegroundColor Green
    }
    else {
        Write-Host ("[FAIL] {0,-28} 期望 {1}，实际 {2}" -f $Name, $Expected, $Result.Status) -ForegroundColor Red
        Write-Host ("       响应: {0}" -f $Result.Content)
        $script:failures++
    }
}

Write-Host "验证地址: $BaseUrl"
Write-Host ''

$payload = @{ name = 'Alice'; email = 'alice@example.com' }
$created = Invoke-Api -Method Post -Uri $BaseUrl -Body $payload
Assert-Status '新增用户' $created 201
if (-not $created.Content) {
    throw '新增接口没有返回响应体，无法取得 id。'
}
$user = $created.Content | ConvertFrom-Json
Write-Host ("       新增 id = {0}" -f $user.id)
Write-Host ''

Assert-Status '查询全部' (Invoke-Api -Method Get -Uri $BaseUrl) 200
Assert-Status '查询单条' (Invoke-Api -Method Get -Uri "$BaseUrl/$($user.id)") 200

$update = @{ name = 'Alice Lee'; email = 'alice.lee@example.com' }
Assert-Status '修改用户' (Invoke-Api -Method Put -Uri "$BaseUrl/$($user.id)" -Body $update) 200
Assert-Status '查询修改结果' (Invoke-Api -Method Get -Uri "$BaseUrl/$($user.id)") 200

$badEmail = @{ name = 'Bad'; email = 'not-an-email' }
Assert-Status '非法邮箱应返回 400' (Invoke-Api -Method Post -Uri $BaseUrl -Body $badEmail) 400

$blankName = @{ name = '   '; email = 'blank@example.com' }
Assert-Status '空白姓名应返回 400' (Invoke-Api -Method Post -Uri $BaseUrl -Body $blankName) 400

Assert-Status '不存在用户应返回 404' (Invoke-Api -Method Get -Uri "$BaseUrl/999999") 404
Assert-Status '删除用户' (Invoke-Api -Method Delete -Uri "$BaseUrl/$($user.id)") 204
Assert-Status '删除后查询应返回 404' (Invoke-Api -Method Get -Uri "$BaseUrl/$($user.id)") 404

Write-Host ''
if ($script:failures -eq 0) {
    Write-Host '全部检查通过。' -ForegroundColor Green
    exit 0
}
Write-Host ("有 {0} 项检查失败。" -f $script:failures) -ForegroundColor Red
exit 1
