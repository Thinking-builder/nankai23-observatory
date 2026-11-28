"""Create the editable course defense slide deck."""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

BG = "131A15"
PANEL = "1E2920"
INK = "EFF2E8"
MUTED = "B4C4B6"
ACCENT = "D4F580"


def rectangle(slide, x, y, width, height, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(fill)
    shape.line.fill.background()


def text(slide, x, y, width, height, content, size, color=INK, bold=False):
    frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height)).text_frame
    frame.word_wrap = True
    for index, line in enumerate(content.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(5)
        run = paragraph.add_run()
        run.text = line
        run.font.name = "Microsoft YaHei"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = RGBColor.from_string(color)


def make_slide(deck, section, title):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(BG)
    rectangle(slide, .54, .49, .07, .33, ACCENT)
    text(slide, .69, .47, 11.7, .35, section, 13, ACCENT)
    text(slide, .64, .89, 12.2, .85, title, 32, INK, True)
    text(slide, .65, 7.02, 12, .27, "天文观测档案  /  互联网数据库开发", 9, MUTED)
    return slide


def picture(slide, file, x=.73, y=1.87, width=7.12):
    slide.shapes.add_picture(str(file), Inches(x), Inches(y), width=Inches(width))


def screenshot(deck, section, title, file, details):
    slide = make_slide(deck, section, title)
    picture(slide, file)
    rectangle(slide, 8.14, 1.87, 4.36, 4.71, PANEL)
    text(slide, 8.35, 2.13, 3.95, 4.15, details, 18)
    return slide


def build_presentation(path, identity, evidence):
    deck = Presentation()
    deck.slide_width = Inches(13.3333)
    deck.slide_height = Inches(7.5)
    intro = make_slide(deck, "课程设计 / DEEP FIELD ARCHIVE", "天文观测档案")
    picture(intro, evidence / "site-home.png", .72, 1.92, 7.4)
    text(intro, 8.35, 2.25, 4.1, 1.1, "团队展示与深空观测数据平台", 24, INK, True)
    text(intro, 8.35, 3.55, 4.1, 1.85, "队名 " + identity["team"] + "\n组员 " + "、".join(m["name"] for m in identity["members"]), 16, MUTED)

    screenshot(deck, "前台 / OBSERVATION", "分类筛选驱动实时图表", evidence / "site-filter.png",
               "选择星云、星团或星系\n\n读取数据库聚合后的目录、场次、时长\n\n选中柱条查看日期与时长")
    screenshot(deck, "后台 / OPERATIONS", "发布和审核在后台闭环", evidence / "admin-moderation.png",
               "维护团队及成员资料\n\n草稿、公开两种笔记状态\n\n留言先审核，再公开\n\n管理动作写入审计表")

    model = make_slide(deck, "架构 / Yii2 Advanced", "从浏览器到 13 张业务表")
    for index, (title, detail) in enumerate([
        ("控制器", "请求路由\n权限校验\n表单验证"),
        ("模型", "PDO 查询\n写入事务\nSQL 聚合"),
        ("视图", "响应式前台\n独立管理布局\n动态图表"),
        ("数据库", "角色与成员\n内容与留言\n观测与审计"),
    ]):
        x = .74 + index * 3
        rectangle(model, x, 2.07, 2.8, 3.78, PANEL)
        text(model, x + .14, 2.35, 2.5, .55, title, 24, ACCENT, True)
        text(model, x + .14, 3.21, 2.5, 2.36, detail, 17)
    text(model, .76, 6.13, 11.8, .55, "数据库初始化 · data/install.sql     |     前端图表 · /api/atlas", 15, MUTED)

    screenshot(deck, "个人作业 / WEB LAB", "请求、扩展、原型和 WordPress", evidence / "wordpress-home.png",
               "作业 1 · GET / POST 与 jQuery，观测阅读灯扩展\n\n作业 2 · 可编辑原型与双端模板\n\n作业 3 · WordPress 模块与主题实装")

    for start in range(0, len(identity["members"]), 4):
        group = identity["members"][start:start+4]
        work = make_slide(deck, "协作 / GIT", "组员分工与工作量")
        text(work, .73, 1.83, 11.8, .46, "组长 " + "、".join(m["name"] for m in identity["members"] if m["role"] == "组长"), 18, ACCENT, True)
        for index, member in enumerate(group):
            y = 2.48 + index * .91
            rectangle(work, .74, y, 11.7, .78, PANEL)
            identity_line = " / ".join(member[key] for key in ("name", "student_id", "role") if member[key])
            text(work, .85, y+.1, 3.13, .58, identity_line or "成员", 14)
            text(work, 4.06, y+.08, 8.2, .65, member["contribution"] or "数据表、MVC 文件、文档及工作量待补录", 12, MUTED)
        text(work, .77, 6.38, 11.8, .43, "协作记录 · Git 提交历史与仓库任务看板", 15, MUTED)
    demo = make_slide(deck, "验收 / LIVE DEMO", "演示顺序")
    text(demo, .79, 2.03, 11.8, 4.5,
         "01   首页选择星云并查看当夜观测时长\n\n02   访客提交留言，后台审核后回到前台查看\n\n03   后台发布笔记、登记观测并核对操作日志\n\n04   进入作业下载，查看个人 ZIP、团队文档与录屏",
         21)
    deck.save(str(path))
