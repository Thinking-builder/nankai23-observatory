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

COURSE = ROOT / "coursework"
DATA = ROOT / "data"
TEAM = ["需求文档", "设计文档", "实现文档", "用户手册", "部署文档", "项目展示"]
PERSONAL = ["Web 前端初探", "Web 前端设计", "开源建站工具初试"]
REPORT_CSS = """
@page{size:A4;margin:18mm 18mm 17mm}
*{box-sizing:border-box}
body{margin:0;color:#242629;font:11pt/1.65 'Songti SC','SimSun',serif}
header{text-align:center;padding:2px 0 9px;margin-bottom:10px;border-bottom:1px solid #c3beb6}
h1{font-size:23pt;font-weight:600;line-height:1.3;margin:5px 0 9px}
.ident{font-size:10pt;line-height:1.7;white-space:pre-wrap;margin:0}
h2{font-size:14pt;line-height:1.4;margin:13px 0 7px;break-after:avoid;color:#5e4938}
h3{font-size:11pt;margin:10px 0 5px;break-after:avoid}
p{margin:6px 0 10px;text-align:justify;orphans:3;widows:3}
a{color:#5e4938;overflow-wrap:anywhere}ul,ol{padding-left:22px}li{margin-bottom:5px}
table{width:100%;border-collapse:collapse;font:9pt/1.4 'Songti SC',serif;margin:8px 0}
th,td{border-bottom:1px solid #c3beb6;text-align:left;padding:5px 6px;overflow-wrap:anywhere}
th{border-top:1px solid #6d6254;background:#f3f0eb}tr{break-inside:avoid}thead{display:table-header-group}
figure{margin:10px 0 11px;break-inside:avoid}
img{display:block;width:auto;max-width:100%;max-height:80mm;margin:0 auto;object-fit:contain}
figcaption{font:9pt/1.5 'Songti SC',serif;color:#6d6254;text-align:left;margin-top:5px}
.figure-pair{display:flex;align-items:flex-start;gap:12px;break-inside:avoid;margin:12px 0}
.figure-pair figure{width:calc(50% - 6px);margin:0}.figure-pair img{max-height:58mm}
strong{font-weight:700;color:#352b24}
pre{background:#f3f1ed;border-left:2px solid #9b8068;padding:8px 10px;white-space:pre-wrap;break-inside:avoid;margin:9px 0}
code{font:8pt/1.45 Menlo,monospace;overflow-wrap:anywhere}
.page-break{break-before:page}
.flow{display:flex;align-items:center;gap:6px;margin:12px 0;break-inside:avoid}
.flow span{flex:1;border:1px solid #aaa;padding:7px 4px;text-align:center;font-size:9pt}
.flow b{font-weight:400}
.module-map{display:grid;grid-template-columns:1fr 1fr;gap:8px;break-inside:avoid;margin:10px 0}
.module-map>div{border:1px solid #b4a393;padding:7px;text-align:center;background:#f8f6f2}
.module-map p{font-size:9pt;text-align:center;margin:4px 0}.module-shared{grid-column:1/-1}
.relation-map{border-block:1px solid #c3beb6;margin:10px 0;padding:6px 8px;background:#f8f6f2}
.relation-map p{font-size:9.5pt;margin:4px 0}
.showcase img{max-height:67mm}
body.design{font-size:10.5pt;line-height:1.5}
.design .module-map{gap:5px;margin:7px 0}.design .module-map>div{padding:4px}
.design .module-map p{margin:1px 0;font-size:8.8pt;line-height:1.35}
.design .relation-map{padding:3px 7px;margin:6px 0}.design .relation-map p{font-size:9pt;line-height:1.25;margin:2px 0}
.design .flow{margin:7px 0}.design .flow span{padding:5px 2px;font-size:8.8pt}
.dictionary h2{margin-top:0}.dictionary h3{font-size:9.5pt;margin:5px 0 2px}
.dictionary p{font-size:9pt;margin:4px 0 8px}
.dictionary table{font-size:8.5pt;line-height:1.12;margin:2px 0 4px}
.dictionary th,.dictionary td{padding:1px 4px}
.dictionary th:nth-child(1){width:25%}.dictionary th:nth-child(2){width:12%}
.dictionary th:nth-child(3){width:25%}.dictionary th:nth-child(4){width:38%}
.dictionary-page-2 table{font-size:9pt;line-height:1.2}.dictionary-page-2 th,.dictionary-page-2 td{padding:2px 4px}
.dictionary-block{break-inside:avoid}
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
    """Two compact appendix pages with actual fields, constraints and meanings."""
    parts = []
    with sqlite3.connect(":memory:") as db:
        db.executescript((DATA / "install.sql").read_text(encoding="utf-8"))
        items = list(TABLES.items())
        for page, group in enumerate([items[:7], items[7:]], 1):
            page_html = [f'<div class="page-break"></div><div class="dictionary dictionary-page-{page}">', f'<h2>数据字典（{page}/2）</h2>',
                         '<p>表名统一加 obs_ 前缀。PK为主键，FK为外键，NN为非空，UQ为唯一。整数主键可由SQLite生成；空值规则和默认值依实际安装SQL列示。</p>']
            for name, (label, descriptions) in group:
                columns = db.execute(f"PRAGMA table_info({name})").fetchall()
                fks = {r[3]: r[2] + "." + r[4] for r in db.execute(f"PRAGMA foreign_key_list({name})")}
                unique = set()
                for idx in db.execute(f"PRAGMA index_list({name})").fetchall():
                    cols = db.execute(f'PRAGMA index_info("{idx[1]}")').fetchall()
                    if idx[2] and len(cols) == 1: unique.add(cols[0][2])
                checks = {('obs_team_profile','id'):'=1', ('obs_team_members','status'):'active/hidden', ('obs_sky_targets','distance_ly'):'≥0', ('obs_sky_observations','duration_min'):'>0', ('obs_portal_posts','status'):'draft/published', ('obs_portal_messages','status'):'pending/approved/hidden'}
                page_html += [f'<div class="dictionary-block"><h3>{name}　{label}</h3>', '<table><thead><tr><th>字段</th><th>类型</th><th>约束</th><th>含义与默认</th></tr></thead><tbody>']
                for c, meaning in zip(columns, descriptions.split(","), strict=True):
                    rules=[]
                    if c[5]:rules.append('PK')
                    if c[3]:rules.append('NN')
                    if c[1] in unique:rules.append('UQ')
                    if (name,c[1]) in checks:rules.append(checks[(name,c[1])])
                    detail=meaning
                    if c[1] in fks:detail+='；FK→'+fks[c[1]].removeprefix('obs_')
                    if c[4] is not None:detail+='；默认 '+c[4]
                    page_html.append('<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in [c[1],c[2],' / '.join(rules) or '可空',detail])+'</tr>')
                page_html.append('</tbody></table></div>')
            page_html.append('</div>');parts.append(''.join(page_html))
    return ''.join(parts)


def identity_lines(identity, single=False):
    if single:
        return "南开23级老兵\n" + identity["name"] + "　学号 " + identity["student_id"] + "　" + identity["role"]
    return "南开23级老兵\n组长 王雨萌（2311819）　组员 欧阳子恒（2313212）"


def render_pdf(browser, source, title, label, target, appendix="", *, personal=False):
    md = source.read_text(encoding="utf-8") + appendix
    first_heading = next((line[2:] for line in md.splitlines() if line.startswith("# ")), title)
    display_title = first_heading
    md = "\n".join(line for line in md.splitlines() if not line.startswith("# ") and not line.startswith("**南开") and not line.startswith("**组员"))
    markup = markdown.markdown(md, extensions=["tables", "fenced_code", "md_in_html"])
    content = (
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
        f'<base href="{source.parent.as_uri()}/"><style>{REPORT_CSS}</style>'
        f'<body class="{"personal" if personal else ("team design" if source.stem == "设计文档" else ("team showcase" if source.stem == "项目展示" else "team"))}"><header><h1>{escape(display_title)}</h1>'
        f'<p class="ident">{escape(label)}</p></header>{markup}</body></html>'
    )
    with TemporaryDirectory(dir=ROOT / "runtime") as temporary:
        doc = Path(temporary) / "report.html"
        doc.write_text(content, encoding="utf-8")
        page = browser.new_page()
        page.goto(doc.as_uri())
        page.evaluate("document.fonts.ready")
        broken = page.evaluate("Array.from(document.images).filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
        if broken:
            raise RuntimeError(f"Report images missing: {broken}")
        page.pdf(
            path=target, prefer_css_page_size=True, print_background=True,
            display_header_footer=True,
            header_template=f'<div style="width:100%;margin:0 18mm;border-bottom:0.5px solid #c3beb6;padding-bottom:5px;font:13.5px serif;color:#6d6254">互联网数据库开发 · {escape(title)}</div>',
            footer_template='<div style="width:100%;text-align:center;font:11px serif;color:#6d6254"><span class="pageNumber"></span></div>',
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
        return [(extension, "插件/extension.zip"), (folder / "README.md", "使用说明.md"),
                *directory_files(folder / "experiment", "实验/"),
                *directory_files(folder / "evidence", "证据/")]
    if number == 2:
        return [
            (folder / "README.md", "README.md"),
            (folder / "报告.md", "报告.md"),
            (folder / "Axure设计说明.md", "Axure设计说明.md"),
            (folder / "模板选型.md", "模板选型.md"),
            (folder / "模板来源.json", "模板来源.json"),
            *directory_files(folder / "axure", "axure/"),
            *directory_files(folder / "axure-html", "axure-html/"),
            *directory_files(folder / "evidence", "evidence/"),
            *directory_files(folder / "templates", "templates/"),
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


def build_personal(browser, members, downloads, assignment=None):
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
            archive = DATA / "personal" / name
            if assignment is not None and number != assignment:
                if not archive.is_file():raise FileNotFoundError(archive)
                assignments.append((archive, name))
                continue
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


def build(personal_only=False, assignment=None, team_docs=None):
    if assignment is not None and not personal_only:
        raise ValueError("--assignment requires --personal-only")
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
    downloads = dict(previous) if personal_only or team_docs else {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(EDGE) if EDGE.exists() else None, args=["--allow-file-access-from-files"])
        if not personal_only:
            git_log = subprocess.check_output(["git", "log", "-10", "--pretty=format:%h %ad %s", "--date=short"], cwd=ROOT, encoding="utf-8")
            for index, title in enumerate(TEAM, 1):
                if team_docs and title not in team_docs:continue
                extras = "\n\n" + dictionary() if title == "设计文档" else ""
                name = f"{prefix}{title}{suffix}.pdf"
                render_pdf(browser, COURSE / f"team/{title}.md", title, identity_lines(identity), DATA / "team" / name, extras)
                downloads[f"team-{index}"] = {"file": name, "title": title, "group": "team"}
        if not team_docs:
            build_personal(browser, members, downloads, assignment=assignment)
        browser.close()
    if not personal_only:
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
    parser.add_argument("--assignment", type=int, choices=[1,2,3], help="With --personal-only, rebuild only this assignment; preserve others")
    parser.add_argument("--team-docs", nargs="+", choices=TEAM, help="Rebuild named team PDFs and recording only")
    args=parser.parse_args()
    if args.personal_only and args.team_docs:parser.error("Choose either --personal-only or --team-docs")
    build(args.personal_only, assignment=args.assignment, team_docs=args.team_docs)
