from pathlib import Path
from html import escape
import json,sys

P=Path(__file__).resolve().parents[1]
BG='#F8F6F1'; NAVY='#24364A'; INK='#253244'; MUTED='#596575'; ACC='#A66132'; LINE='#D6D0C4'; PALE='#EDE9E0'
BODY='Microsoft YaHei, Arial, sans-serif'; TITLE='SimSun, Cambria, serif'
def tx(x,y,s,size=24,color=INK,bold=False,family=None,anchor='start'):
    attrs=f' font-size="{size}" fill="{color}"'
    if family:attrs+=f' font-family="{family}"'
    if bold:attrs+=' font-weight="bold"'
    if anchor!='start':attrs+=f' text-anchor="{anchor}"'
    lines=s.split('\n')
    if len(lines)==1:return f'<text x="{x}" y="{y}"{attrs}>{escape(s)}</text>'
    return f'<text x="{x}" y="{y}"{attrs}>'+''.join(f'<tspan x="{x}" '+(f'y="{y}"' if i==0 else f'dy="{round(size*1.45,2)}"')+f'>{escape(t)}</tspan>' for i,t in enumerate(lines))+'</text>'
def rect(x,y,w,h,fill=PALE,stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'
def ln(x,y,a,b,color=LINE,width=1):
    return f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{color}" stroke-width="{width}"/>'
def group(id,x,y,w,h,body,role=None):
    return f'<g id="{id}" data-pptx-bounds="{x} {y} {w} {h}"'+(f' data-pptx-role="{role}"' if role else '')+'>'+body+'</g>'
def img(name,x,y,w,h):return f'<image href="../images/{name}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet"/>'
def plate(name,x,y,w,h,label=None):
    return img(name,x,y,w,h)+(tx(x,y+h+25,label,18,MUTED) if label else '')
def header(n,title,sub=None):
    return group('title',52,37,1176,91,tx(52,80,title,42,NAVY,True,TITLE)+(tx(54,119,sub,18,MUTED) if sub else ''))
def footer(n):
    return group('footer',52,676,1176,36,ln(52,676,1228,676)+tx(52,702,'南开23级老兵  /  互联网数据库开发课程答辩',18,MUTED)+tx(1228,702,f'{n:02d} / 10',18,MUTED,anchor='end'),'footer')
def save(n,body,cover=False):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" font-family="{BODY}" font-size="24" data-pptx-page-role="'+('cover' if cover else 'ending' if n==10 else 'content')+'">'
    svg+=f'<rect id="page-background" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="{BG}"/>'+body+'</svg>'
    (P/'svg_output').mkdir(exist_ok=True)
    (P/'svg_output'/f'{n:02d}_slide.svg').write_text(svg)
def node(x,y,w,h,label,sub=None):
    return rect(x,y,w,h,'#FFFFFF',LINE)+tx(x+w/2,y+35,label,24,NAVY,True,anchor='middle')+(tx(x+w/2,y+65,sub,18,MUTED,anchor='middle') if sub else '')

def first_five():
    # 01 Photo carries identity; one dark plate protects the academic cover text.
    body='<image id="nebula-background" data-pptx-role="background" href="../images/deep-field.jpg" x="0" y="0" width="1280" height="720" preserveAspectRatio="xMidYMid slice"/>'
    body+='<defs><linearGradient id="scrim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0D1724" stop-opacity="0.92"/><stop offset="1" stop-color="#0D1724" stop-opacity="0.12"/></linearGradient></defs><rect id="cover-scrim" data-pptx-role="decoration" x="0" y="0" width="1280" height="720" fill="url(#scrim)"/>'
    body+=group('cover-title',72,105,1070,285,tx(76,141,'互联网数据库开发 · 课程设计',24,'#E7D5BF')+tx(72,275,'天文观测档案',76,'#FFFFFF',True,TITLE)+ln(76,321,422,321,'#C68B56',3)+tx(76,363,'团队主页与观测数据管理',28,'#F6EEE4',family=TITLE))
    body+=group('team-identity',76,470,750,160,tx(76,507,'南开23级老兵',28,'#FFFFFF',True)+tx(76,556,'组长  王雨萌  2311819',24,'#F6EEE4')+tx(76,597,'组员  欧阳子恒  2313212',24,'#F6EEE4'))
    body+=group('cover-caption',76,674,1130,36,tx(76,699,'Yii2 Advanced  /  SQLite',18,'#E7D5BF')+tx(1206,699,'M42 猎户座大星云 · NASA / ESA',18,'#E7D5BF',anchor='end'),'footer')
    save(1,body,True)
    # 02 Two responsibility lanes converge on shared data; no false hierarchy.
    b=header(2,'项目目标与完成情况','团队主页承载介绍，数据库应用承载查询、发布与审核')
    b+=group('public-lane',52,161,540,302,tx(52,193,'访客',28,NAVY,True,TITLE)+ln(52,216,592,216,ACC,2)+tx(54,265,'认识团队  /  查询观测',28,NAVY)+tx(54,322,'阅读笔记  /  提交留言',28,NAVY)+tx(54,387,'公开内容可浏览，留言提交后待审。',24)+tx(54,435,'前台首页、观测区、笔记与留言区',18,MUTED))
    b+=group('admin-lane',688,161,540,302,tx(688,193,'管理员',28,NAVY,True,TITLE)+ln(688,216,1228,216,ACC,2)+tx(690,265,'维护资料  /  发布内容',28,NAVY)+tx(690,322,'审核留言  /  登记观测',28,NAVY)+tx(690,387,'身份与状态控制维护操作。',24)+tx(690,435,'后台管理、登录、审核与操作日志',18,MUTED))
    b+=group('shared-data',52,484,1176,160,ln(322,484,322,516,NAVY,2)+ln(958,484,958,516,NAVY,2)+rect(52,518,1176,115,NAVY)+tx(78,561,'Yii2 Advanced  +  SQLite',28,'#FFFFFF',True)+tx(78,604,'同一套业务数据：13张表，连接团队、观测、内容与管理。',24,'#FFFFFF'))
    save(2,b+footer(2))
    # 03 Three actual UI views read as a sequence, with legible native captions.
    b=header(3,'前台的主要设计','团队主页 + 数据库应用：先认识团队，再进入观测与交流')
    for i,(name,label,headline,desc) in enumerate([
      ('site-home.png','01  首页','原彩星云建立主题','项目标题附近展示真实队名，\n首屏提供观测与作业入口。'),
      ('site-team.png','02  成员区','姓名与职责直接可见','王雨萌负责前台，欧阳子恒\n负责后台，介绍真实团队。'),
      ('site-atlas.png','03  观测区','分类联动三类信息','统计、图表、目录同步更新；\n图表支持指针与键盘焦点。')]):
      x=52+i*400
      unit=tx(x,184,label,18,ACC,True)+img(name,x,206,376,229.125)+ln(x,457,x+376,457)+tx(x,498,headline,28,NAVY,True,TITLE)+tx(x,546,desc,24)
      b+=group(f'frontend-{i}',x,157,376,480,unit)
    save(3,b+footer(3))
    # 04 Four modules enumerate all tables; relation lines identify the two key joins.
    b=header(4,'数据库设计','13张业务表：按职责分组，关系围绕观测与笔记展开')
    modules=[('团队资料 · 4表',['team_profile · team_roles','team_members · team_links']),('观测目录 · 3表',['sky_categories · sky_targets','sky_observations']),('内容交流 · 4表',['portal_posts · portal_tags','portal_post_tags · portal_messages']),('管理与追踪 · 2表',['admin_users · admin_audit'])]
    for i,(title,lines) in enumerate(modules):
      y=157+i*112
      b+=group(f'tables-{i}',52,y,470,105,tx(52,y+29,title,24,NAVY,True)+tx(52,y+62,'\n'.join(lines),20,MUTED)+ln(52,y+102,522,y+102))
    diag=tx(574,183,'主要关系',28,NAVY,True,TITLE)
    diag+=node(574,215,170,78,'成员','team_members')+node(806,215,170,78,'观测','sky_observations')+node(1038,215,190,78,'天体','sky_targets')
    diag+=ln(744,251,806,251,NAVY,2)+tx(760,239,'1:N',18,ACC)+ln(976,251,1038,251,NAVY,2)+tx(991,239,'N:1',18,ACC)
    diag+=node(1038,335,190,78,'分类','sky_categories')+ln(1133,293,1133,335,NAVY,2)+tx(1146,322,'N:1',18,ACC)
    diag+=ln(659,293,659,456,NAVY,2)+tx(674,399,'1:N',18,ACC)
    diag+=node(574,456,170,78,'笔记','portal_posts')+node(806,456,170,78,'关联表','portal_post_tags')+node(1038,456,190,78,'标签','portal_tags')
    diag+=ln(744,493,806,493,NAVY,2)+tx(760,480,'1:N',18,ACC)+ln(976,493,1038,493,NAVY,2)+tx(991,480,'N:1',18,ACC)
    diag+=tx(574,590,'一场观测同时关联成员和天体。',24)+tx(574,625,'笔记通过关联表支持多个标签。',24)
    b+=group('database-relations',574,157,654,488,diag)
    b+=group('table-prefix',52,619,470,33,tx(52,644,'表名统一使用 obs_ 前缀；图中省略前缀。',18,MUTED))
    save(4,b+footer(4))
    # 05 Request chain + source tree: precision matters more than decorative shapes.
    b=header(5,'Yii2与MVC实现','同一条分类查询请求，依次经过控制器、模型和前端视图')
    flow=tx(52,186,'GET /atlas?category=1',24,NAVY,True)
    flow+=node(52,217,234,88,'Controller','actionAtlas()')+ln(286,261,333,261,ACC,2)+node(333,217,230,88,'Model','Portal::atlas')
    flow+='''<g id="request-arrow" data-pptx-authoring="preset" data-pptx-object="shape" data-pptx-prst="rightArrow" data-pptx-frame="608 231 55 24" fill="#A66132" stroke="none"><path d="M 608 237 L 651 237 L 651 231 L 663 243 L 651 255 L 651 249 L 608 249 Z"/></g>'''
    flow+=node(688,217,220,88,'SQLite','分类、天体、观测')+ln(908,261,955,261,ACC,2)+node(955,217,273,88,'JSON → View','atlas.js 更新页面')
    flow+=tx(52,352,'控制器校验分类参数；模型聚合结果；视图负责呈现。',24)
    b+=group('mvc-path',52,152,1176,224,flow)
    left=tx(52,423,'真实前台目录',28,NAVY,True,TITLE)+tx(52,467,'frontend/controllers/SiteController.php\ncommon/models/Portal.php\nfrontend/views/site/\nfrontend/web/assets/js/atlas.js',20)
    b+=group('frontend-tree',52,397,560,254,left)
    right=tx(688,423,'后台采用相同分层',28,NAVY,True,TITLE)+tx(688,467,'backend/controllers/AdminController.php\ncommon/models/Admin.php\nbackend/views/admin/',20)+tx(688,589,'查询逻辑留在模型，页面展示留在视图；\n后台修改与日志写入使用同一事务。',24)
    b+=group('backend-mvc',688,397,540,254,right)
    save(5,b+footer(5))

def assignment_table():
    xs=[52,232,730]; widths=[180,498,498]; heights=[44,96,96,96]
    values=[['课程要求','王雨萌 · 2311819','欧阳子恒 · 2313212'],
      ['作业一\n请求与插件','httpbin 表单；jQuery 摘要切换\nChrome 插件：表单草稿保存与恢复','JSONPlaceholder；jQuery 代码折叠\nChrome 插件：GET / POST 响应对照'],
      ['作业二\n原型与模板','Axure：读书会报名\n前台 Blog / 后台 Dashboard','Axure：自习座位预约\n前台 Album / 后台 Tabler Vertical'],
      ['作业三\nWordPress','巡夜准备手册\n阶段清单与侧栏锚点导航','时角观测日志\n文章日期、摘要与卡片布局']]
    native=[];fallback='';y=153
    for r,row in enumerate(values):
      cells=[]
      for c,v in enumerate(row):
        x=xs[c];fill=NAVY if r==0 else ('#EDE9E0' if c==0 else BG);color='#FFFFFF' if r==0 else INK
        size=20;bold=(r==0 or c==0)
        fallback+=rect(x,y,widths[c],heights[r],fill)+ln(x,y+heights[r],x+widths[c],y+heights[r],LINE)
        # Match whitespace in fallback and payload when a single cell wraps.
        vv=v.replace('\n',' \n')
        fallback+=tx(x+14,y+(29 if r==0 else 35),vv,size,color,bold)
        cells.append({**({'paragraphs':[{'text':line,'align':'l'} for line in v.split('\n')]} if '\n' in v else {'text':v}),'fill':fill,'color':color,'align':'l','valign':'top','bold':bold,'font_size':size,'padding':{'left':14,'right':12,'top':12,'bottom':8},'borders':{'left':{'style':'none'},'right':{'style':'none'},'top':{'style':'none'},'bottom':{'style':'solid','color':LINE,'width':1}}})
      native.append(cells);y+=heights[r]
    data={'schema':'ppt-master.semantic-table.v2','name':'assignment-comparison','x':52,'y':153,'width':1176,'height':sum(heights),'columns':native[0],'rows':native[1:],'column_widths':widths,'row_heights':heights,'style':{'font_family':'Microsoft YaHei','font_size':20,'header_font_size':20,'band_row':False}}
    return '<g id="assignment-comparison" data-pptx-bounds="52 153 1176 332" data-pptx-replace-with="table"><metadata type="application/json">'+escape(json.dumps(data,ensure_ascii=False))+'</metadata>'+fallback+'</g>'

def verification_table():
    values=['分类接口：星云 2 / 4 / 380','页面检查：6种宽度 × 5条路径','12份 PDF，共27页','6份个人 ZIP 内报告与 PDF 一致','13个下载文件已核对']
    rows=[];fallback=''
    for i,v in enumerate(values):
        y=215+i*47
        fallback+=rect(740,y,488,47,BG)+tx(740,y+31,v,24,NAVY if i==0 else INK,i==0)
        rows.append([{'text':v,'fill':BG,'color':NAVY if i==0 else INK,'font_size':24,'bold':i==0,'align':'l','valign':'middle','padding':{'left':0,'right':0,'top':0,'bottom':0},'borders':{k:{'style':'none'} for k in ['left','right','top','bottom']}}])
    data={'schema':'ppt-master.semantic-table.v2','name':'verification-results','x':740,'y':215,'width':488,'height':235,'rows':rows,'column_widths':[488],'row_heights':[47]*5,'style':{'font_family':'Microsoft YaHei','font_size':24,'band_row':False}}
    return '<g id="verification-results" data-pptx-bounds="740 215 488 235" data-pptx-replace-with="table"><metadata type="application/json">'+escape(json.dumps(data,ensure_ascii=False))+'</metadata>'+fallback+'</g>'

def last_five():
    b=header(6,'核心演示一：分类查询','点击“星云”，统计、每夜时长图和天体目录采用同一分类条件')
    for x,name,label,data in [(52,'site-atlas.png','筛选前 · 全部分类','6个目标 / 12场观测 / 990分钟'),(688,'site-filter.png','筛选后 · 星云','2个目标 / 4场观测 / 380分钟')]:
      b+=group('filter-before' if x==52 else 'filter-after',x,153,540,419,tx(x,182,label,24,NAVY,True)+img(name,x,201,540,329.0625)+tx(x,558,data,24,ACC,True))
    text=tx(52,608,'2个目标：M42、M8   ·   4场：观测记录条数   ·   380分钟：四条记录的时长之和',24,NAVY)
    text+=tx(52,646,'70 + 65 + 115 + 130 = 380 分钟。日期、场次与时长为课程演示数据。',18,MUTED)
    b+=group('metric-meaning',52,580,1176,78,text)
    save(6,b+footer(6))
    b=header(7,'核心演示二：留言审核','公开状态由后台审核决定，修改与操作日志同步写入')
    flow=''
    steps=[('访客提交','POST /message'),('进入待审','pending'),('后台审核','approved'),('前台公开','仅查询 approved')]
    for i,(name,sub) in enumerate(steps):
      x=52+i*303
      flow+=node(x,157,267,88,name,sub)
      if i<3:flow+=ln(x+267,201,x+303,201,ACC,2)
    b+=group('message-lifecycle',52,150,1176,106,flow)
    for i,(name,label) in enumerate([('site-message.png','访客端：提交与公开留言'),('admin-moderation.png','管理员：审核并保存状态'),('admin-audit.png','操作日志：追踪修改')]):
      x=52+i*400
      b+=group(f'moderation-evidence-{i}',x,281,376,284,img(name,x,281,376,229.125)+tx(x,547,label,24,NAVY,True))
    b+=group('transaction-explanation',52,587,1176,72,tx(52,613,'后台访问控制与 CSRF 校验保护维护入口；待审留言不会出现在公开查询中。',24)+tx(52,648,'Admin::save() 在同一事务中保存业务修改与 obs_admin_audit；出错时回滚。',18,MUTED))
    save(7,b+footer(7))
    b=header(8,'两人的个人作业','相同课程要求，不同网页、插件功能、原型主题与 WordPress 布局')+assignment_table()
    # Evidence strips are deliberately subordinate to the editable comparison table.
    b+=group('wang-evidence',52,499,570,155,img('wang-prototype.jpg',52,499,243,138.14)+img('wang-plugin.png',311,499,175,134.62)+tx(504,526,'报名原型',18,MUTED)+tx(504,558,'草稿插件',18,MUTED))
    b+=group('ouyang-evidence',658,499,570,155,img('ouyang-prototype.jpg',658,499,243,138.14)+img('ouyang-plugin.png',922,499,73,138.32)+tx(1011,526,'座位原型',18,MUTED)+tx(1011,558,'响应插件',18,MUTED)+tx(1011,602,'POST 为模拟响应',18,ACC)+tx(1011,633,'移动原型为静态布局',18,MUTED))
    save(8,b+footer(8))
    b=header(9,'分工、版本与部署','各负责一套 MVC；数据库与报告共同完成，工作量各占50%')
    for x,name,role,files in [(52,'王雨萌 · 50%','组长 / 前台','common/models/Portal.php\nfrontend/controllers/SiteController.php\nfrontend/views/site/'),(688,'欧阳子恒 · 50%','组员 / 后台','common/models/Admin.php\nbackend/controllers/AdminController.php\nbackend/views/admin/')]:
      b+=group('division-wang' if x==52 else 'division-ouyang',x,153,540,200,tx(x,184,name,28,NAVY,True,TITLE)+tx(x,221,role,18,ACC)+tx(x,263,files,20))
    b+=group('git-record',52,381,580,273,tx(52,412,'本地 Git 版本记录',28,NAVY,True,TITLE)+tx(52,455,'1339cac  Yii2 框架部署适配\n013e098  前端界面视觉优化\n37608f1  针对个人作业的优化',20)+tx(52,577,'当前没有配置远程仓库，未进行 GitHub 推送。',24,ACC,True)+tx(52,627,'代码版本由 Git 保存；SQLite 数据库需单独备份。',18,MUTED))
    b+=group('startup',688,381,540,273,tx(688,412,'本地启动',28,NAVY,True,TITLE)+tx(688,455,'composer install --prefer-dist\nphp init --env=Development\nphp yii migrate --interactive=0\nsh scripts/serve.sh',20)+tx(688,605,'前台 :8080  /  后台 :8083',24,NAVY,True))
    save(9,b+footer(9))
    b=header(10,'验证结果与交付','查询结果与留言公开状态，已经由数据库实际驱动')
    b+=group('download-evidence',52,166,640,471,img('site-downloads.png',52,166,640,390)+tx(52,590,'下载页集中提供个人作业与团队文档',24,NAVY,True)+tx(52,630,'交付包括源码、SQL、PDF报告、个人实验与原型工程。',18,MUTED))
    right=tx(740,191,'已核对的结果',28,NAVY,True,TITLE)
    right+=ln(740,460,1228,460)+tx(740,507,'实现范围',28,NAVY,True,TITLE)+tx(740,551,'本地运行的课程演示系统。\n初始观测为示例数据；\n尚未进行线上部署和并发验证。',24)
    b+=group('verification-heading',740,166,488,40,tx(740,191,'已核对的结果',28,NAVY,True,TITLE))
    b+=verification_table()
    b+=group('implementation-scope',740,460,488,191,ln(740,460,1228,460)+tx(740,507,'实现范围',28,NAVY,True,TITLE)+tx(740,551,'本地运行的课程演示系统。\n初始观测为示例数据；\n尚未进行线上部署和并发验证。',24))
    save(10,b+footer(10))

if __name__=='__main__':
    if sys.argv[1]=='first': first_five()
    elif sys.argv[1]=='last': last_five()
