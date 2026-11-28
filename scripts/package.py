"""Build the course PDFs, presentation, ZIP archives and download index."""
import argparse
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
@page{size:A4;margin:17mm 18mm 16mm}
*{box-sizing:border-box}
body{margin:0;color:#242629;font:10.5pt/1.65 'Songti SC','SimSun',serif}
header{text-align:center;padding:8px 0 16px;margin-bottom:18px}

h1{font-size:29pt;font-weight:600;line-height:1.3;margin:9px 0 16px}
.ident{font:10pt/1.65 'Songti SC',serif;white-space:pre-wrap}
h2{font:600 15pt/1.4 'Songti SC',serif;margin:18px 0 9px;break-after:avoid}
h3{font-size:12pt;margin:12px 0 7px;break-after:avoid}
p{margin:7px 0 11px}a{color:#5e4938}
ul,ol{padding-left:22px}li{margin-bottom:5px}
table{break-inside:avoid;width:100%;border-collapse:collapse;font:9pt/1.5 'PingFang SC',sans-serif;margin:12px 0}
th,td{border-bottom:1px solid #c3beb6;text-align:left;padding:7px 6px;overflow-wrap:anywhere}
th{border-top:1px solid #292929;background:#f3f0eb}
tr{break-inside:avoid}thead{display:table-header-group}
img{display:block;max-width:100%;max-height:66mm;margin:10px auto;object-fit:contain}
p:has(img),pre{break-inside:avoid}
code{font:8.8pt/1.5 Menlo,monospace;overflow-wrap:anywhere}
pre{background:#f3f1ed;padding:10px;white-space:pre-wrap}
.page-break{break-before:page}
body.personal{font-size:10pt;line-height:1.45}
body.personal img{max-height:47mm}
body.personal h1{font-size:24pt}
body.team h1{font-size:28pt}
.flow{display:flex;align-items:center;gap:7px;margin:14px 0;break-inside:avoid}.flow span{flex:1;border:1px solid #aaa;padding:9px;text-align:center;font-size:9pt}.flow b{font-weight:400}
.dictionary table{font-size:8pt;line-height:1.4}
.dictionary td,.dictionary th{padding:4px}.dictionary th:first-child{width:24%}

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
    lines = ["<div class='page-break'></div><div class='dictionary' markdown='1'>", "## 数据字典", "",
             "字段清单中的类型与约束以 data/install.sql 为准。id 为主键，带 _id 的字段按关系引用；状态字段采用 CHECK 约束。完整字段与业务含义如下。", "",
             "| 表（统一省略 obs_ 前缀） | 字段与含义 |",
             "| --- | --- |"]
    with sqlite3.connect(":memory:") as db:
        db.executescript((DATA / "install.sql").read_text(encoding="utf-8"))
        for name, (label, descriptions) in TABLES.items():
            columns = db.execute(f"PRAGMA table_info({name})").fetchall()
            fields = "；".join(f"{c[1]}（{c[2]}，{desc}）" for c, desc in zip(columns, descriptions.split(","), strict=True))
            lines.append(f"| {name.removeprefix('obs_')}<br>{label} | {fields} |")
    return "\n".join(lines) + "\n</div>"


def identity_lines(identity, single=False):
    if single:
        return "姓名 " + identity["name"] + "\n学号 " + (identity["student_id"] or "待填写")
    member_lines = []
    for member in identity["members"]:
        details = " ".join(member[key] for key in ("name", "student_id", "role", "contribution") if member[key])
        member_lines.append("组员 " + details)
    return "队名 " + identity["team"] + "\n" + "\n".join(member_lines)


def render_pdf(browser, source, title, label, target, appendix="", *, personal=False):
    md = source.read_text(encoding="utf-8") + appendix
    first_heading = next((line[2:] for line in md.splitlines() if line.startswith("# ")), title)
    display_title = first_heading.split("：", 1)[-1] if not personal else title
    if not personal:
        md = "\n".join(line for line in md.splitlines() if not line.startswith("# ") and not line.startswith("**南开") and not line.startswith("**组员"))
    markup = markdown.markdown(md, extensions=["tables", "fenced_code", "md_in_html"])
    content = (
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
        f'<base href="{source.parent.as_uri()}/"><style>{REPORT_CSS}</style>'
        f'<body class="{"personal" if personal else "team"}"><header><h1>{escape(display_title)}</h1>'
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
        page.pdf(
            path=target, prefer_css_page_size=True, print_background=True,
            display_header_footer=True,
            header_template=f'<div style="width:100%;margin:0 18mm;border-bottom:0.5px solid #c3beb6;padding-bottom:4px;font:11px serif;color:#6d6254">互联网数据库开发 · {escape(title)}</div>',
            footer_template='<div style="width:100%;text-align:center;font:9px serif;color:#6d6254"><span class="pageNumber"></span></div>',
        )
        page.close()


def write_zip(destination, inputs):
    with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=7) as archive:
        for source, name in inputs:
            archive.write(source, name)


def directory_files(folder, prefix):
    return [(item, prefix + item.relative_to(folder).as_posix()) for item in sorted(folder.rglob("*")) if item.is_file() and not item.name.startswith(".")]


def personal_inputs(number, folder, evidence_dir, extension):
    if number == 1:
        write_zip(extension, directory_files(folder / "extension", ""))
        evidence = [(img, "证据/" + img.name) for img in sorted(evidence_dir.glob("lab-*"))]
        evidence += [(img, "证据/" + img.name) for img in sorted(evidence_dir.glob("extension-*.png"))]
        lab = "lab.js" if folder.parent.name == "欧阳子恒" else "lab-queue.js"
        return [(extension, "插件/extension.zip"), (ROOT / "frontend/web/assets/js" / lab, "实验/" + lab), *evidence]
    if number == 2:
        prototype = directory_files(folder / "prototype", "原型/")
        if folder.parent.name == "王雨萌":
            return prototype + [(img, "证据/" + img.name) for img in sorted(evidence_dir.glob("prototype*.png"))]
        return [
            *prototype,
            (ROOT / "frontend/web/assets/css/site.css", "前后台布局/site.css"),
            (ROOT / "backend/web/assets/css/admin.css", "前后台布局/admin.css"),
            (EVIDENCE / "site-home.png", "前后台布局/前台.png"),
            (EVIDENCE / "admin-profile.png", "前后台布局/后台.png"),
        ]
    inputs = [
        *directory_files(folder / "theme", "WordPress实验/theme/"),
        (COURSE / "personal/欧阳子恒/03/setup-wordpress.ps1", "WordPress实验/setup-wordpress.ps1"),
        (COURSE / "personal/欧阳子恒/03/install-content.php", "WordPress实验/install-content.php"),
    ]
    if (folder / "site.json").is_file():
        inputs.append((folder / "site.json", "WordPress实验/site.json"))
    else:
        inputs.append((ROOT / "frontend/web/assets/img/deep-field.jpg", "WordPress实验/theme/deep-field.jpg"))
    return inputs + [(img, "证据/" + img.name) for img in sorted(evidence_dir.glob("wordpress-*.png"))]


def checked_part(value):
    if value and any(char in value for char in '<>:"/\\|?*'):
        raise ValueError(f"Invalid filename component: {value}")
    return value


def build_personal(browser, members, downloads):
    bundles = ROOT / "runtime/个人作业"
    bundles.mkdir(exist_ok=True)
    for index, member in enumerate(members, 1):
        owner = checked_part(member["name"])
        source = checked_part(member.get("personal_source", ""))
        root = COURSE / "personal" / source
        evidence_dir = root / "evidence" if source else EVIDENCE
        fields = "_".join(checked_part(value) for value in (member["student_id"], owner) if value)
        suffix = f"({fields})" if fields else (f"_{index}" if len(members) > 1 else "")
        assignments = []
        for number, title in enumerate(PERSONAL, 1):
            folder = root / f"{number:02}"
            name = f"作业{number}{suffix}.zip"
            report = folder / "报告.pdf"
            extension = ROOT / "runtime" / f"extension-{index}.zip"
            render_pdf(browser, folder / "报告.md", f"作业{number} · {title}", identity_lines(member, single=True), report, personal=True)
            archive = DATA / "personal" / name
            write_zip(archive, [(report, "报告.pdf"), *personal_inputs(number, folder, evidence_dir, extension)])
            assignments.append((archive, name))
            downloads[f"personal-{number}-{index}"] = {
                "file": name, "title": f"作业{number} · {title}", "group": "personal", "owner": owner,
            }
        if owner:
            write_zip(bundles / f"{owner}.zip", assignments)


def build(personal_only=False):
    (ROOT / "runtime").mkdir(exist_ok=True)
    for group in ("team", "personal"):
        (DATA / group).mkdir(exist_ok=True)
    identity = json.loads((DATA / "identity.json").read_text(encoding="utf-8-sig"))
    members = identity["members"]
    team = checked_part(identity["team"])
    ids = "_".join(checked_part(m["student_id"]) for m in members if m["student_id"])
    suffix = f"({ids})" if ids else ""
    prefix = f"{team}_" if team else ""
    manifest = DATA / "downloads.json"
    previous = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    downloads = {key: item for key, item in previous.items() if item["group"] == "team"} if personal_only else {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(EDGE) if EDGE.exists() else None, args=["--allow-file-access-from-files"])
        if not personal_only:
            git_log = subprocess.check_output(["git", "log", "-10", "--pretty=format:%h %ad %s", "--date=short"], cwd=ROOT, encoding="utf-8")
            for index, title in enumerate(TEAM, 1):
                extras = "\n\n" + dictionary() if title == "设计文档" else ""
                name = f"{prefix}{title}{suffix}.pdf"
                render_pdf(browser, COURSE / f"team/{title}.md", title, identity_lines(identity), DATA / "team" / name, extras)
                downloads[f"team-{index}"] = {"file": name, "title": title, "group": "team"}
        build_personal(browser, members, downloads)
        browser.close()
    if not personal_only:
        name = f"{prefix}项目展示{suffix}.pptx"
        from pptx import Presentation
        old_deck = DATA / "team" / previous["team-6"]["file"]
        deck = Presentation(old_deck)
        for shape in deck.slides[0].shapes:
            if shape.has_text_frame and shape.text.startswith("队名 "):
                shape.text = "队名 " + identity["team"] + "\n组员 " + "、".join(m["name"] for m in members)
        for slide in deck.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    if "架构 / PHP MVC" in shape.text:
                        shape.text = shape.text.replace("架构 / PHP MVC", "架构 / Yii2 Advanced")
                    if shape.text.startswith("组长 "):
                        shape.text = "组长 " + "、".join(m["name"] for m in members if m["role"] == "组长")
                    if shape.text == "王雨萌" or shape.text.startswith("王雨萌 / "):
                        shape.text = "王雨萌 / 2311819 / 组长"
                    if shape.text == "欧阳子恒" or shape.text.startswith("欧阳子恒 / "):
                        shape.text = "欧阳子恒 / 2313212 / 组员"
        deck.save(DATA / "team" / name)
        downloads["team-6"] = {"file": name, "title": "项目展示", "group": "team"}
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--personal-only", action="store_true")
    build(parser.parse_args().personal_only)
