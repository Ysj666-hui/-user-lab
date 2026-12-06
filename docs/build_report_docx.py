"""Build the experiment report as a Word document."""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[1]
sys.path.insert(0, str(WORKSPACE))

import docx_helpers as H  # noqa: E402

OUT = ROOT / "实验一_实验报告.docx"


def set_normal_style(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    pf = style.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)


def setup_page(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    # Header
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("实验一 搭建 Web 基础项目")
    H.set_run_font(hr, size=9, color=(120, 120, 120))
    ppr = hp._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "B8C4D6")
    borders.append(bottom)
    ppr.append(borders)

    # Footer page number
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run("第 ")
    H.set_run_font(r1, size=9, color=(80, 80, 80))
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    fr = OxmlElement("w:r")
    ft = OxmlElement("w:t")
    ft.text = "1"
    fr.append(ft)
    fld.append(fr)
    fp._p.append(fld)
    r2 = fp.add_run(" 页")
    H.set_run_font(r2, size=9, color=(80, 80, 80))


def add_cover(doc: Document) -> None:
    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("个人项目实训")
    H.set_run_font(r, size=15, bold=False, color=(60, 60, 60))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(42)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("实验一 搭建 Web 基础项目")
    H.set_run_font(r, size=26, bold=True, ascii_font="Times New Roman", east_font="黑体")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(58)
    r = p.add_run("实 验 报 告")
    H.set_run_font(r, size=20, bold=False, ascii_font="Times New Roman", east_font="黑体")

    for label, value in [
        ("姓　　名", "________________"),
        ("学　　号", "________________"),
        ("班　　级", "________________"),
        ("指导教师", "________________"),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(f"{label}：{value}")
        H.set_run_font(r, size=14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(72)
    r = p.add_run("2026 年 11 月")
    H.set_run_font(r, size=13, color=(80, 80, 80))

    doc.add_page_break()


def h1(doc: Document, text: str) -> None:
    p = H.add_heading(doc, text, level=1)
    for run in p.runs:
        H.set_run_font(run, size=15, bold=True, ascii_font="Times New Roman", east_font="黑体")


def body(doc: Document, text: str, indent: bool = True) -> None:
    H.add_body(doc, text, space_after=2, indent=indent)


def bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.left_indent = Cm(0.9)
    pf.first_line_indent = Cm(-0.45)
    pf.line_spacing = 1.5
    pf.space_after = Pt(1)
    H.add_rich_runs(p, "• " + text, size=12)


def numbered(doc: Document, idx: int, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.left_indent = Cm(0.9)
    pf.first_line_indent = Cm(-0.9)
    pf.line_spacing = 1.5
    pf.space_after = Pt(2)
    H.add_rich_runs(p, f"{idx}. {text}", size=12)


def code(doc: Document, text: str) -> None:
    H.add_code_block(doc, text, width_cm=14.4)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0


def table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
    H.add_data_table(doc, {"headers": headers, "rows": rows, "widths": widths, "font_size": 10})
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0


def build() -> None:
    doc = Document()
    set_normal_style(doc)
    setup_page(doc)
    add_cover(doc)

    h1(doc, "一、实验目的")
    body(doc, "在 Windows 上使用 Spring Boot、MyBatis 和 MySQL 搭建用户信息 CRUD 后端，"
              "掌握 Maven 项目结构、分层设计、依赖注入、参数校验、单元测试、接口调试和"
              "可执行 jar 打包，为后续实验二、实验三提供可运行的后端基础。")

    h1(doc, "二、实验环境")
    table(doc, ["项目", "实际版本"], [
        ["操作系统", "Windows 11"],
        ["JDK", "Microsoft OpenJDK 17.0.19"],
        ["Maven", "Apache Maven 3.9.16（IntelliJ IDEA 自带）"],
        ["IDEA", "IntelliJ IDEA 2026.2.2"],
        ["Spring Boot", "3.5.0"],
        ["MyBatis Starter", "3.0.4"],
        ["MySQL", "MySQL Community Server 26.7.0"],
        ["数据库端口", "3306"],
    ], [4.6, 10.0])
    body(doc, "实验指导建议 Maven 3.9.11、IDEA 2026.2.3；本机实际安装的是 Maven 3.9.16、"
              "IDEA 2026.2.2。补丁版本不同不影响本实验功能，项目在 pom.xml 中固定了 "
              "Spring Boot 和 MyBatis 的版本。")

    h1(doc, "三、项目结构")
    code(doc, """user-lab/
├─ backend/
│  ├─ pom.xml
│  └─ src/
│     ├─ main/
│     │  ├─ java/com/example/userlab/
│     │  │  ├─ UserLabApplication.java
│     │  │  ├─ User.java
│     │  │  ├─ UserMapper.java
│     │  │  ├─ UserService.java
│     │  │  └─ UserController.java
│     │  └─ resources/application.yml
│     └─ test/
│        ├─ java/com/example/userlab/UserServiceTest.java
│        └─ resources/mockito-extensions/org.mockito.plugins.MockMaker
├─ db/init.sql
├─ scripts/verify-crud.ps1
└─ README.md""")

    h1(doc, "四、数据库设计")
    body(doc, "数据库名为 user_lab，字符集 utf8mb4。users 表保存用户编号、姓名和邮箱，"
              "id 由数据库自增，新增时不需要客户端提供。")
    table(doc, ["字段", "类型", "约束", "说明"], [
        ["id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "用户编号"],
        ["name", "VARCHAR(50)", "NOT NULL", "姓名"],
        ["email", "VARCHAR(100)", "NOT NULL", "邮箱"],
    ], [2.8, 3.8, 5.5, 2.5])

    body(doc, "初始化 SQL 如下（实际执行时把密码替换为本机实验密码，密码不写入代码仓库）：")
    code(doc, """CREATE DATABASE IF NOT EXISTS user_lab CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'labuser'@'localhost' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON user_lab.* TO 'labuser'@'localhost';
USE user_lab;
CREATE TABLE IF NOT EXISTS users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL
);""")

    h1(doc, "五、核心代码说明")
    table(doc, ["文件", "作用"], [
        ["UserLabApplication", "Spring Boot 启动类"],
        ["User", "用户实体，使用 @NotBlank、@Email、@Size 做参数校验"],
        ["UserMapper", "MyBatis Mapper，用注解写 5 条 CRUD SQL"],
        ["UserService", "业务层，处理“用户不存在”并返回 404"],
        ["UserController", "REST 控制器，映射 /api/users"],
    ], [5.0, 9.6])

    body(doc, "请求从 Controller 进入，先由 @Valid 触发字段校验，再交给 Service 处理业务，"
              "最后通过 Mapper 的注解 SQL 访问 MySQL。查询结果按列名填充 User，"
              "再由 Spring 转成 JSON。")
    code(doc, """HTTP 请求
  → UserController（接收 JSON、@Valid 校验）
  → UserService（业务判断）
  → UserMapper（MyBatis 注解 SQL）
  → MySQL users 表""")

    body(doc, "数据源配置从环境变量读取账号密码，避免把真实密码写进 application.yml：")
    code(doc, """spring:
  datasource:
    url: jdbc:mysql://localhost:3306/user_lab?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai
    username: ${DB_USER}
    password: ${DB_PASSWORD}

mybatis:
  configuration:
    map-underscore-to-camel-case: true""")

    body(doc, "Mapper 使用 #{...} 绑定参数，避免字符串拼接 SQL；@Options 把数据库生成的 id 写回 User：")
    code(doc, """@Mapper
public interface UserMapper {
    @Select("SELECT id,name,email FROM users ORDER BY id")
    List<User> findAll();

    @Select("SELECT id,name,email FROM users WHERE id=#{id}")
    User findById(@Param("id") Long id);

    @Insert("INSERT INTO users(name,email) VALUES(#{name},#{email})")
    @Options(useGeneratedKeys = true, keyProperty = "id")
    int insert(User user);

    @Update("UPDATE users SET name=#{name},email=#{email} WHERE id=#{id}")
    int update(User user);

    @Delete("DELETE FROM users WHERE id=#{id}")
    int delete(@Param("id") Long id);
}""")

    body(doc, "Service 在新增时清除客户端传入的 id；查询不到用户时抛出 404；"
              "更新和删除都以 URL 中的 id 为准。")
    code(doc, """public User create(User user) {
    user.setId(null);
    mapper.insert(user);
    return user;
}

public User get(Long id) {
    User user = mapper.findById(id);
    if (user == null) {
        throw new ResponseStatusException(HttpStatus.NOT_FOUND, "User not found");
    }
    return user;
}""")

    h1(doc, "六、单元测试")
    body(doc, "在 backend 目录执行 mvn test。测试使用 Mockito 模拟 UserMapper，"
              "不需要启动 MySQL。实际执行结果如下：")
    code(doc, """[INFO] Running com.example.userlab.UserServiceTest
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.614 s
[INFO] Results:
[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS""")
    body(doc, "两个测试分别验证：新增用户时忽略客户端传入的 id，使用数据库生成的自增 id；"
              "查询不存在的用户时抛出 404 的 ResponseStatusException。")
    body(doc, "测试资源配置了 mock-maker-subclass，用于兼容不允许 JVM 自附加的环境；"
              "测试逻辑和断言不变。")

    h1(doc, "七、打包结果")
    body(doc, "执行 mvn clean package，测试通过后由 spring-boot-maven-plugin 重新打包：")
    code(doc, """[INFO] --- spring-boot:3.5.0:repackage (repackage) @ backend ---
[INFO] Replacing main artifact ...\\target\\backend-0.0.1-SNAPSHOT.jar
[INFO] BUILD SUCCESS
[INFO] Total time:  5.354 s""")
    body(doc, "生成的可执行 jar 位于 backend/target/backend-0.0.1-SNAPSHOT.jar，约 26.7 MB，"
              "包含内嵌 Tomcat，不需要另外安装外部 Tomcat。")

    h1(doc, "八、CRUD 接口实测")
    body(doc, "启动后端后执行 scripts/verify-crud.ps1。脚本实际新增、查询、修改、删除一条记录，"
              "并检查非法邮箱、空白姓名和不存在的用户，10 项检查全部通过，退出码为 0。")
    code(doc, """验证地址: http://localhost:8080/api/users

[PASS] 新增用户                         HTTP 201
       新增 id = 1
[PASS] 查询全部                         HTTP 200
[PASS] 查询单条                         HTTP 200
[PASS] 修改用户                         HTTP 200
[PASS] 查询修改结果                       HTTP 200
[PASS] 非法邮箱应返回 400                  HTTP 400
[PASS] 空白姓名应返回 400                  HTTP 400
[PASS] 不存在用户应返回 404                 HTTP 404
[PASS] 删除用户                         HTTP 204
[PASS] 删除后查询应返回 404                 HTTP 404

全部检查通过。""")
    table(doc, ["步骤", "请求", "预期", "实际", "实际响应/说明"], [
        ["新增", "POST /api/users", "201", "201", "返回 id=2，name/email 正确"],
        ["列表", "GET /api/users", "200", "200", "返回包含 id=2 的 JSON 数组"],
        ["详情", "GET /api/users/2", "200", "200", "返回 id=2 的用户"],
        ["修改", "PUT /api/users/2", "200", "200", "name 改为 Alice Lee，email 同步更新"],
        ["删除", "DELETE /api/users/2", "204", "204", "无响应体"],
        ["删除后查询", "GET /api/users/2", "404", "404", "Not Found"],
        ["非法邮箱", "POST /api/users", "400", "400", "Bad Request"],
        ["空白姓名", "POST /api/users", "400", "400", "Bad Request"],
        ["不存在用户", "GET /api/users/999999", "404", "404", "Not Found"],
    ], [2.2, 3.7, 1.5, 1.5, 5.7])

    body(doc, "关键响应原文：")
    code(doc, """// POST 201
{"id":2,"name":"Alice","email":"alice@example.com"}

// GET 200（列表）
[{"id":2,"name":"Alice","email":"alice@example.com"}]

// PUT 200
{"id":2,"name":"Alice Lee","email":"alice.lee@example.com"}

// 非法邮箱 400
{"timestamp":"2026-11-20T13:12:22.011+00:00","status":400,"error":"Bad Request","path":"/api/users"}

// 不存在用户 404
{"timestamp":"2026-11-20T13:12:22.031+00:00","status":404,"error":"Not Found","path":"/api/users/999999"}""")

    body(doc, "修改后直接查询数据库，确认数据已经真实落库：")
    code(doc, """mysql> SELECT id,name,email FROM user_lab.users ORDER BY id;
+----+-----------+-------------------------+
| id | name      | email                   |
+----+-----------+-------------------------+
|  2 | Alice Lee | alice.lee@example.com   |
+----+-----------+-------------------------+
1 row in set""")
    body(doc, "执行删除后再次查询，users 表记录数为 0，说明删除已真实落库。")
    code(doc, """mysql> SELECT COUNT(*) AS remaining FROM user_lab.users;
+-----------+
| remaining |
+-----------+
|         0 |
+-----------+""")

    body(doc, "后端启动日志关键行：")
    code(doc, """Tomcat started on port 8080 (http) with context path '/'
Started UserLabApplication in 2.962 seconds
HikariPool-1 - Start completed.""")

    h1(doc, "九、遇到的问题与解决")
    numbered(doc, 1, "系统没有 mvn 命令：改用 IntelliJ IDEA 自带的 Maven 3.9.16，"
                     "并把 JDK 17 设置为 JAVA_HOME。")
    numbered(doc, 2, "Mockito 默认 inline mock maker 初始化失败：当前运行环境不允许 JVM 自附加，"
                     "增加 mock-maker-subclass 测试配置后，两个测试正常通过；测试逻辑未改变。")
    numbered(doc, 3, "spring-boot:repackage 卡在下载依赖：补齐缺失的 jna-platform-5.13.0 后，"
                     "离线重新打包成功，生成可执行 jar。")
    numbered(doc, 4, "PowerShell 默认禁止运行脚本：执行前用 "
                     "Set-ExecutionPolicy -Scope Process Bypass 临时放开当前窗口，"
                     "或直接按 README 手工执行 CRUD 命令。")

    h1(doc, "十、实验总结")
    body(doc, "本实验完成了从数据库设计、Maven 项目搭建、分层代码编写、参数校验、"
              "单元测试到可执行 jar 打包的完整流程。通过 @RestController 暴露 REST 接口，"
              "MyBatis 注解完成对象与 SQL 的映射，Spring 的依赖注入把 Controller、Service、"
              "Mapper 串联起来；实际 CRUD、400 和 404 测试均符合预期。")
    body(doc, "后续实验可以在此基础上增加分页、统一异常响应、认证授权和前端页面。"
              "本次实验也让我熟悉了环境变量管理数据库密码、用单元测试隔离数据库、"
              "以及按启动日志和状态码逐层排查问题的方法。")

    doc.save(OUT)
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
