"""Build the course PDFs, presentation, ZIP archives and download index."""
from html import escape
import json
from pathlib import Path
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import markdown
from playwright.sync_api import sync_playwright

from capture import EDGE, EVIDENCE, ROOT
from presentation import build_presentation

COURSE = ROOT / "coursework"
DATA = ROOT / "data"
TEAM = ["需求文档", "设计文档", "实现文档", "用户手册", "部署文档"]
PERSONAL = ["Web 前端初探", "Web 前端设计", "开源建站工具初试"]
REPORT_CSS = """
@page {size:A4;margin:14mm 15mm 15mm}
*{box-sizing:border-box}body{margin:0;color:#202925;font:11pt/1.57 'Microsoft YaHei',sans-serif}
header{background:#1b3229;color:#fff;padding:15px 19px;border-top:4px solid #739653}
header small{font:9pt Consolas;color:#ddf3a6}h1{margin:3px 0;font-size:23pt}
.ident{margin:0;font-size:9pt;color:#dbe6de;white-space:pre-wrap}
h2{font-size:15pt;color:#254a37;margin:19px 0 7px;break-after:avoid}
h3{font-size:11pt;margin:11px 0 4px;break-after:avoid}
p{margin:6px 0 9px}ul,ol{padding-left:22px;margin:7px 0}
a{color:#29583e}code{font-family:Consolas,'Microsoft YaHei',monospace;font-size:9pt;overflow-wrap:anywhere}
pre{margin:8px 0;background:#f2f5ef;padding:9px;white-space:pre-wrap;break-inside:avoid}
table{width:100%;border-collapse:collapse;margin:6px 0 12px;font-size:9pt}
th,td{padding:5px 6px;border:1px solid #c2d1c4;text-align:left;overflow-wrap:anywhere}
th{background:#e4ede2;color:#264836}thead{display:table-header-group}tr{break-inside:avoid}
img{display:block;width:auto;max-width:100%;max-height:98mm;border:1px solid #b9cabb;break-inside:avoid}
img+p{font-size:9pt}p:has(img){break-inside:avoid;margin:9px 0}
.flow{display:flex;align-items:center;justify-content:space-between;gap:5px;margin:10px 0;break-inside:avoid}
.flow span{flex:1;background:#edf4ea;border:1px solid #bdcfbd;text-align:center;padding:8px 4px;font-size:9pt}
.flow b{color:#517958}
"""
TABLES = {
    "obs_team_profile": ("团队对外资料", "资料编号,展示标题,副标题,简介,修改时间"),
    "obs_team_roles": ("成员角色", "角色编号,职责名"),
    "obs_team_members": ("团队成员", "成员编号,角色编号,显示姓名,简介,头像缩写,排序,公开状态"),
    "obs_team_links": ("成员链接", "链接编号,成员编号,显示文本,目的地址"),
    "obs_sky_categories": ("天体分类", "分类编号,分类名,颜色"),
    "obs_sky_targets": ("天体目录", "目标编号,分类编号,Messier 编号,天体名称,星座,距离光年"),
    "obs_sky_observations": ("观测日志", "观测编号,目标编号,成员编号,观测日期,时长分钟,观测说明"),
    "obs_portal_posts": ("观测笔记", "笔记编号,作者编号,标题,摘要,正文,发布状态,发布时间,更新日期"),
    "obs_portal_tags": ("笔记标签", "标签编号,标签名"),
    "obs_portal_post_tags": ("笔记标签关联", "笔记编号,标签编号"),
    "obs_portal_messages": ("访客留言", "留言编号,访客昵称,留言正文,审核状态,创建时间"),
    "obs_admin_users": ("管理员账户", "管理员编号,登录名,口令哈希,创建时间"),
    "obs_admin_audit": ("管理操作审计", "审计编号,操作者,变更动作,创建时间"),
}


def dictionary():
    parts = []
    with sqlite3.connect(":memory:") as db:
        db.executescript((DATA / "install.sql").read_text(encoding="utf-8"))
        for name, (label, descriptions) in TABLES.items():
            columns = db.execute(f"PRAGMA table_info({name})").fetchall()
            foreign = {row[3]: f"{row[2]}.{row[4]}" for row in db.execute(f"PRAGMA foreign_key_list({name})")}
            lines = [f"### {name} · {label}", "", "| 字段 | 类型 | 约束 | 默认值 | 语义 |", "| --- | --- | --- | --- | --- |"]
            for info, description in zip(columns, descriptions.split(","), strict=True):
                _, field, dtype, required, default, primary = info
                flags = [part for part in ["PK" if primary else "", "NOT NULL" if required else "", foreign.get(field, "")] if part]
                lines.append(f"| `{field}` | {dtype} | {', '.join(flags)} | {default or '—'} | {description} |")
            parts.append("\n".join(lines))
    return "\n\n".join(parts)


def identity_lines(identity, single=False):
    if single:
        member = identity
        return "姓名 " + member["name"] + "\n学号 " + member["student_id"]
    member_lines = []
    for member in identity["members"]:
        details = " ".join(member[key] for key in ("name", "student_id", "role", "contribution") if member[key])
        member_lines.append("组员 " + details)
    return "队名 " + identity["team"] + "\n" + "\n".join(member_lines)


def render_pdf(browser, source, title, label, target, appendix=""):
    md = source.read_text(encoding="utf-8") + appendix
    markup = markdown.markdown(md, extensions=["tables", "fenced_code"])
    content = (
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
        f'<base href="{source.parent.as_uri()}/"><style>{REPORT_CSS}</style>'
        f'<body><header><small>互联网数据库开发 / COURSEWORK</small><h1>{escape(title)}</h1>'
        f'<p class="ident">{escape(label)}</p></header>{markup}</body></html>'
    )
    with TemporaryDirectory(dir=ROOT / "runtime") as temporary:
        doc = Path(temporary) / "report.html"
        doc.write_text(content, encoding="utf-8")
        page = browser.new_page()
        page.goto(doc.as_uri())
        broken = page.evaluate("Array.from(document.images).filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
        if broken:
            raise RuntimeError(f"Report images missing: {broken}")
        page.pdf(path=target, prefer_css_page_size=True, print_background=True)
        page.close()


def write_zip(destination, inputs):
    with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=7) as archive:
        for source, name in inputs:
            archive.write(source, name)


def directory_files(folder, prefix):
    return [(item, prefix + item.relative_to(folder).as_posix()) for item in sorted(folder.rglob("*")) if item.is_file()]


def personal_inputs(number, folder):
    if number == 1:
        extension = ROOT / "runtime/extension.zip"
        write_zip(extension, directory_files(folder / "extension", ""))
        evidence = [(img, "证据/" + img.name) for img in sorted(EVIDENCE.glob("lab-*"))]
        evidence += [(img, "证据/" + img.name) for img in sorted(EVIDENCE.glob("extension-*.png"))]
        return [(extension, "插件/extension.zip"), (ROOT / "public/assets/js/lab.js", "实验/lab.js"), *evidence]
    if number == 2:
        return [
            *directory_files(folder / "prototype", "原型/"),
            (ROOT / "public/assets/css/site.css", "前后台布局/site.css"),
            (ROOT / "public/assets/css/admin.css", "前后台布局/admin.css"),
            (EVIDENCE / "site-home.png", "前后台布局/前台.png"),
            (EVIDENCE / "admin-profile.png", "前后台布局/后台.png"),
        ]
    return [
        *directory_files(folder / "theme", "WordPress实验/theme/"),
        (ROOT / "public/assets/img/deep-field.jpg", "WordPress实验/theme/deep-field.jpg"),
        (folder / "setup-wordpress.ps1", "WordPress实验/setup-wordpress.ps1"),
        (folder / "install-content.php", "WordPress实验/install-content.php"),
    ]


def checked_part(value):
    if value and any(char in value for char in '<>:"/\\|?*'):
        raise ValueError(f"Invalid filename component: {value}")
    return value


def build():
    (ROOT / "runtime").mkdir(exist_ok=True)
    for group in ("team", "personal"):
        (DATA / group).mkdir(exist_ok=True)
    identity = json.loads((DATA / "identity.json").read_text(encoding="utf-8-sig"))
    members = identity["members"]
    team = checked_part(identity["team"])
    ids = "_".join(checked_part(m["student_id"]) for m in members if m["student_id"])
    suffix = f"({ids})" if ids else ""
    prefix = f"{team}_" if team else ""
    downloads = {}
    git_log = subprocess.check_output(["git", "log", "-10", "--pretty=format:%h %ad %s", "--date=short"], cwd=ROOT, encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(EDGE) if EDGE.exists() else None, args=["--allow-file-access-from-files"])
        for title in TEAM:
            extras = {"设计文档": "\n\n" + dictionary(), "实现文档": "\n\n```text\n" + git_log + "\n```\n"}.get(title, "")
            name = f"{prefix}{title}{suffix}.pdf"
            render_pdf(browser, COURSE / f"team/{title}.md", title, identity_lines(identity), DATA / "team" / name, extras)
            downloads[f"team-{len(downloads)+1}"] = {"file": name, "title": title, "group": "team"}
        for number, title in enumerate(PERSONAL, 1):
            folder = COURSE / f"personal/{number:02}"
            for index, member in enumerate(members, 1):
                name_fields = f'{checked_part(member["student_id"])}_{checked_part(member["name"])}'
                suffix_person = f"({name_fields})" if name_fields != "_" else (f"_{index}" if len(members) > 1 else "")
                name = f"作业{number}{suffix_person}.zip"
                report = ROOT / "runtime" / f"personal-{number}-{index}.pdf"
                render_pdf(browser, folder / "报告.md", f"作业{number} · {title}", identity_lines(member, single=True), report)
                write_zip(DATA / "personal" / name, [(report, "报告.pdf"), *personal_inputs(number, folder)])
                downloads[f"personal-{number}-{index}"] = {"file": name, "title": f"作业{number} · {title}", "group": "personal"}
        browser.close()
    name = f"{prefix}项目展示{suffix}.pptx"
    build_presentation(DATA / "team" / name, identity, EVIDENCE)
    downloads["team-6"] = {"file": name, "title": "项目展示", "group": "team"}
    manifest = DATA / "downloads.json"
    previous = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    recording = ROOT / "runtime" / "demo.mp4"
    if not recording.is_file() and "team-7" in previous:
        recording = DATA / "team" / checked_part(previous["team-7"]["file"])
    if recording.is_file():
        name = f"{prefix}录屏讲解{suffix}.mp4"
        target = DATA / "team" / name
        if not target.exists() or target.read_bytes() != recording.read_bytes():
            target.write_bytes(recording.read_bytes())
        downloads["team-7"] = {"file": name, "title": "录屏讲解", "group": "team"}
    current_files = {(item["group"], item["file"]) for item in downloads.values()}
    for item in previous.values():
        group, filename = item["group"], item["file"]
        path = DATA / group / checked_part(filename)
        if group in {"team", "personal"} and (group, filename) not in current_files and path.is_file():
            path.unlink()
    manifest.write_text(json.dumps(downloads, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Built {len(downloads)} downloads.")


if __name__ == "__main__":
    build()
