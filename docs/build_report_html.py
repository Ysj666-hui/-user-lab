"""Convert the experiment markdown report into a styled HTML file.

Usage: python build_report_html.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "实验记录.md"
DST = ROOT / "实验一_实验报告.html"


def inline(text: str) -> str:
    parts = re.split(r"(\*\*.+?\*\*|`[^`]+`)", text)
    out: list[str] = []
    for token in parts:
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            out.append("<strong>" + html.escape(token[2:-2]) + "</strong>")
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            out.append("<code>" + html.escape(token[1:-1]) + "</code>")
        else:
            out.append(html.escape(token))
    return "".join(out)


def convert(markdown: str) -> str:
    lines = markdown.splitlines()
    out: list[str] = []
    i = 0
    in_list = False

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ol>")
            in_list = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            close_list()
            lang = stripped[3:].strip() or "text"
            code: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            out.append(
                f'<pre class="code {html.escape(lang)}"><code>'
                + html.escape("\n".join(code))
                + "</code></pre>"
            )
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines):
            sep = lines[i + 1].strip()
            if sep.startswith("|") and set(sep.replace("|", "").replace(":", "").replace("-", "").strip()) <= {" "}:
                close_list()
                rows: list[list[str]] = []
                header = [c.strip() for c in stripped.strip("|").split("|")]
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                    i += 1
                out.append("<table><thead><tr>")
                for cell in header:
                    out.append("<th>" + inline(cell) + "</th>")
                out.append("</tr></thead><tbody>")
                for row in rows:
                    out.append("<tr>")
                    for cell in row:
                        out.append("<td>" + inline(cell) + "</td>")
                    out.append("</tr>")
                out.append("</tbody></table>")
                continue

        if not stripped:
            close_list()
            out.append("")
            i += 1
            continue

        if stripped.startswith("#"):
            close_list()
            level = len(stripped) - len(stripped.lstrip("#"))
            title = stripped[level:].strip()
            out.append(f"<h{level}>{inline(title)}</h{level}>")
            i += 1
            continue

        if stripped.startswith("> "):
            close_list()
            out.append('<p class="note">' + inline(stripped[2:]) + "</p>")
            i += 1
            continue

        m = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m:
            if not in_list:
                out.append("<ol>")
                in_list = True
            out.append("<li>" + inline(m.group(1)) + "</li>")
            i += 1
            continue

        if stripped.startswith("- "):
            close_list()
            out.append('<p class="bullet">• ' + inline(stripped[2:]) + "</p>")
            i += 1
            continue

        close_list()
        out.append("<p>" + inline(stripped) + "</p>")
        i += 1

    close_list()
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 2.4cm 2.2cm 2.2cm 2.2cm; }
body {
  font-family: "宋体", "SimSun", serif;
  font-size: 12pt;
  line-height: 1.65;
  color: #1a1a1a;
}
h1 {
  font-family: "黑体", "SimHei", sans-serif;
  font-size: 18pt;
  text-align: center;
  margin: 6pt 0 18pt;
}
h2 {
  font-family: "黑体", "SimHei", sans-serif;
  font-size: 14pt;
  margin: 18pt 0 8pt;
  border-bottom: 1px solid #b8c4d6;
  padding-bottom: 3pt;
}
p { margin: 4pt 0; text-indent: 2em; }
p.note {
  text-indent: 0;
  background: #f2f6fb;
  border-left: 3pt solid #5b7fae;
  padding: 6pt 9pt;
}
p.bullet { text-indent: 0; margin-left: 2em; }
ol { margin: 4pt 0 4pt 2em; padding-left: 1.5em; }
li { margin: 2pt 0; }
code {
  font-family: "Consolas", "Courier New", monospace;
  font-size: 10pt;
  background: #f3f3f3;
  padding: 0 2pt;
}
pre.code {
  font-family: "Consolas", "Courier New", monospace;
  font-size: 9pt;
  line-height: 1.35;
  background: #f7f7f7;
  border: 1px solid #d9d9d9;
  padding: 7pt 9pt;
  white-space: pre-wrap;
  word-break: break-all;
  margin: 6pt 0 10pt;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 8pt 0 12pt;
  font-size: 10.5pt;
}
th, td {
  border: 1px solid #9fb0c8;
  padding: 4pt 5pt;
  vertical-align: top;
}
th { background: #e4ecf7; font-family: "黑体", "SimHei", sans-serif; }
.cover { text-align: center; page-break-after: always; padding-top: 120pt; }
.cover .course { font-size: 14pt; letter-spacing: 4pt; margin-bottom: 60pt; }
.cover .title { font-family: "黑体", "SimHei", sans-serif; font-size: 26pt; font-weight: bold; margin-bottom: 12pt; }
.cover .subtitle { font-family: "黑体", "SimHei", sans-serif; font-size: 18pt; margin-bottom: 70pt; }
.cover table { width: 62%; margin: 0 auto; border: none; font-size: 13pt; }
.cover td { border: none; border-bottom: 1px solid #333; padding: 8pt 4pt; text-align: left; }
.cover td.label { width: 30%; text-align: justify; text-align-last: justify; border-bottom: none; }
.cover .date { margin-top: 80pt; font-size: 13pt; }
.page-break { page-break-before: always; }
"""

COVER = """
<div class="cover">
  <div class="course">个人项目实训</div>
  <div class="title">实验一 搭建 Web 基础项目</div>
  <div class="subtitle">实 验 报 告</div>
  <table>
    <tr><td class="label">姓　　名</td><td>________________</td></tr>
    <tr><td class="label">学　　号</td><td>________________</td></tr>
    <tr><td class="label">班　　级</td><td>________________</td></tr>
    <tr><td class="label">指导教师</td><td>________________</td></tr>
  </table>
  <div class="date">2026 年 11 月</div>
</div>
"""


def main() -> None:
    markdown = SRC.read_text(encoding="utf-8")
    # Drop the markdown title and the blank name line; the cover carries them.
    lines = markdown.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    if lines and lines[0].startswith("> "):
        lines = lines[1:]
    body = convert("\n".join(lines))
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>实验一 搭建 Web 基础项目 实验报告</title>
<style>{CSS}</style>
</head>
<body>
{COVER}
{body}
</body>
</html>
"""
    DST.write_text(doc, encoding="utf-8")
    print(f"Wrote {DST} ({len(doc)} chars)")


if __name__ == "__main__":
    main()
