# user-lab — 实验一 / 实验二 / 实验三

基于 Spring Boot 3.5.0 + MyBatis 3.0.4 + MySQL 8 的用户信息 CRUD 后端，以及
Vue 3 + Vite + Axios 前端。实验一完成 RESTful 后端，实验二完成前后端分离、
CORS 跨域、Axios 联调和 OpenAPI 文档；实验三在同一个仓库中完成 Git 分支、
Pull Request、GitHub Actions 持续集成和冲突练习。

## 1. 项目结构

```text
user-lab/
├─ backend/
│  ├─ pom.xml
│  └─ src/
│     ├─ main/
│     │  ├─ java/com/example/userlab/
│     │  │  ├─ UserLabApplication.java
│     │  │  ├─ User.java
│     │  │  ├─ UserMapper.java
│     │  │  ├─ UserService.java
│     │  │  ├─ UserController.java
│     │  │  └─ CorsConfig.java
│     │  └─ resources/application.yml
│     └─ test/java/com/example/userlab/UserServiceTest.java
├─ frontend/
│  ├─ index.html
│  ├─ package.json
│  ├─ package-lock.json
│  ├─ vite.config.js
│  ├─ src/main.js
│  ├─ src/App.vue
│  └─ dist/                    # npm run build 产物
├─ db/init.sql
├─ scripts/
│  ├─ verify-crud.ps1
│  └─ verify-experiment2.ps1
├─ docs/
│  ├─ 实验一_实验报告.docx / .html
│  ├─ 实验二_实验记录.md
│  ├─ 实验二_实验报告.docx / .html
│  └─ screenshots/
└─ README.md
```

## 2. 环境要求

- JDK 17（本项目 `maven.compiler.release=17`）
- Maven 3.9.x
- MySQL 8.x（本机 3306 端口）
- Node.js 22.18.0 或更新的兼容 LTS 版本
- npm 10.x

检查：

```powershell
java -version
mvn -version
node -v
npm -v
```

## 3. 初始化数据库

用 MySQL 客户端或 Navicat 执行 `db/init.sql`。执行前先把脚本中的
`change_this_password` 换成自己设置的密码。

```sql
CREATE DATABASE IF NOT EXISTS user_lab CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'labuser'@'localhost' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON user_lab.* TO 'labuser'@'localhost';
USE user_lab;
CREATE TABLE IF NOT EXISTS users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL
);
```

## 4. 配置数据库环境变量

在准备运行 Maven 的**同一个 PowerShell 窗口**中设置：

```powershell
$env:DB_USER = 'labuser'
$env:DB_PASSWORD = '你的密码'
```

环境变量只对当前窗口及其子进程有效。不要把真实密码写入
`application.yml`、README 或 Git。

## 5. 运行后端

```powershell
cd backend
mvn test
mvn spring-boot:run
```

启动成功后日志出现：

```text
Tomcat started on port 8080 (http)
Started UserLabApplication
```

## 6. 后端接口

基础地址：`http://localhost:8080/api/users`

| 方法 | 路径 | 说明 | 成功状态码 |
|---|---|---|---|
| GET | `/api/users` | 查询全部用户 | 200 |
| GET | `/api/users/{id}` | 查询单个用户 | 200 |
| POST | `/api/users` | 新增用户 | 201 |
| PUT | `/api/users/{id}` | 修改用户 | 200 |
| DELETE | `/api/users/{id}` | 删除用户 | 204 |

请求体示例：

```json
{
  "name": "Alice",
  "email": "alice@example.com"
}
```

校验规则：`name` 不能为空且不超过 50 字符；`email` 不能为空、格式合法且不超过
100 字符。参数不合法返回 400；用户不存在返回 404。

## 7. 运行前端

```powershell
cd frontend
npm install
npm run dev -- --port 5173 --strictPort
```

浏览器访问 <http://localhost:5173/>。后端需先启动并监听 8080。

前端构建与预览：

```powershell
npm run build
npm run preview -- --port 4173 --strictPort
```

构建产物在 `frontend/dist/`，预览地址为 <http://localhost:4173/>。

## 8. CORS 配置

`CorsConfig.java` 允许以下来源访问 `/api/**`：

- `http://localhost:5173`（Vite 开发服务器）
- `http://localhost:4173`（Vite 预览服务器）

允许方法：`GET`、`POST`、`PUT`、`DELETE`、`OPTIONS`。浏览器地址必须使用
`localhost`，不要混用 `127.0.0.1`；修改 CORS 后需要重启后端。

## 9. OpenAPI 文档

后端已引入 `springdoc-openapi-starter-webmvc-ui:2.8.9`，启动后访问：

- Swagger UI：<http://localhost:8080/swagger-ui/index.html>
- OpenAPI JSON：<http://localhost:8080/v3/api-docs>

`UserController` 使用 `@Tag`、`@Operation`、`@ApiResponses` 标注了 400/404 等
业务边界。自动文档仍需与手工请求互相核对。

## 10. 验证脚本

实验一（CRUD 与 400/404）：

```powershell
cd user-lab
.\scripts\verify-crud.ps1
```

实验二（CORS、CRUD、400/404、OpenAPI，共 29 项）：

```powershell
cd user-lab
.\scripts\verify-experiment2.ps1
```

运行实验二脚本前需先启动后端。预期最后输出 `RESULT 29/29 PASS`，退出码为 0。

## 11. 打包后端

```powershell
cd backend
mvn clean package
java -jar target\backend-0.0.1-SNAPSHOT.jar
```

运行 jar 时仍然需要 `DB_USER`、`DB_PASSWORD` 和正在运行的 MySQL。
不要同时启动两个占用 8080 端口的进程。

## 12. 实验文档

- `docs/实验一_实验报告.docx` / `.html`
- `docs/实验二_实验记录.md`
- `docs/实验二_实验报告.docx` / `.html`
- `docs/screenshots/`：页面、构建预览、Swagger UI 截图

## 13. 常见问题

| 现象 | 排查方向 |
|---|---|
| `Access denied` | 账号、密码、`'labuser'@'localhost'` 授权是否正确 |
| `Communications link failure` | MySQL 服务是否启动、端口是否为 3306 |
| `Port 8080 was already in use` | 停止占用 8080 的程序，或修改 `server.port` |
| `mvn` 找不到 | 安装 Maven 并把 `bin` 加入 Path，或使用 IDEA 自带 Maven |
| `node` / `npm` 找不到 | 安装 Node.js 并重新打开终端，检查 Path |
| 页面报 CORS 错误 | 来源是否为 `http://localhost:5173`、后端是否重启 |
| 前端 400 | 检查请求字段和邮箱格式 |
| 前端 404 | 确认 ID 是否存在，删除后不能再查 |
| Vite 端口被占用 | 停止占用 5173/4173 的程序，保持 `--strictPort` |

## 14. Git 协作与持续集成

`user-lab` 根目录是唯一的 Git 仓库，`backend`、`frontend`、数据库脚本和验证脚本一起提交。

- `main` 是协作基线，功能改动在 `feature/*` 分支完成；
- 通过 Pull Request 审查与合并，PR 模板见 `.github/pull_request_template.md`；
- `.github/workflows/ci.yml` 在 push 到 `main` / `feature/**` 及指向 `main` 的 PR 时运行 backend、frontend 两个 job；
- 后端 job 执行 `mvn --batch-mode test`，前端 job 执行 `npm ci` 与 `npm run build`；
- 工作流只授予 `contents: read`，并用 concurrency 取消同一 ref 的旧运行。

CI 只运行 Mockito 单元测试和前端生产构建，不启动 MySQL，也不进行浏览器联调；数据库 CRUD、CORS 和页面交互仍需要按上面的验证脚本手工检查。Git 只有便携版 MinGit 时，可在 PowerShell 中临时加入 PATH：

```powershell
$env:Path = "$PWD\backend\.tools\MinGit\cmd;$env:Path"
git status
git log --oneline --graph --all --decorate
```
