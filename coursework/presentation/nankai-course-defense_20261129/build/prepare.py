from pathlib import Path
from PIL import Image
import json, shutil

P=Path(__file__).resolve().parents[1]
R=P.parents[2]
assets=json.loads((P/'analysis/selected_assets.json').read_text())
titles=['天文观测档案','项目目标与完成情况','前台的主要设计','数据库设计','Yii2与MVC实现','核心演示一：分类查询','核心演示二：留言审核','两人的个人作业','分工、版本与部署','验证结果与交付']
contents=[
'天文观测档案；南开23级老兵；组长王雨萌 2311819，组员欧阳子恒 2313212；当前原彩星云背景。',
'访客：认识团队、查询观测、阅读笔记、提交留言；管理员：维护资料、发布内容、审核留言、登记观测；Yii2 Advanced与SQLite统一支持。',
'首页、成员区、观测区三张真实页面局部；先介绍真实团队再展示数据；分类统一联动统计、图表和目标列表；图表支持指针与键盘焦点。',
'13张业务表分为团队4、观测3、内容4、管理2；成员—观测—天体，分类—天体；成员—笔记，笔记—关联表—标签；管理员—审计记录。',
'浏览器GET /atlas?category=1 → SiteController::actionAtlas → Portal::atlas → SQLite → JSON → atlas.js更新视图；实际frontend/controllers、common/models、frontend/views/site、frontend/web/assets目录和后台对应文件。',
'全部6目标12场990分钟，星云2目标4场380分钟；2为M42和M8，4为记录条数，380为时长求和；70+65+115+130=380；同一分类条件驱动统计、历史及目录；示例数据用于课程演示。',
'访客提交POST，记录默认pending；后台审核approved；前台仅查询approved；修改与审计在同一事务，失败回滚；真实留言、审核、日志截图；后台访问控制与CSRF。',
'对照两人三项个人作业：王雨萌httpbin表单请求、jQuery摘要、Chrome表单草稿插件；欧阳子恒JSONPlaceholder请求、jQuery代码折叠、Chrome响应对照插件；王雨萌读书会报名Axure原型与Blog/Dashboard模板；欧阳子恒自习座位预约Axure原型与Album/Tabler模板；WordPress巡夜准备手册与时角观测日志；JSONPlaceholder POST为模拟成功不持久化；移动原型为静态布局。',
'王雨萌Portal/SiteController/site视图，欧阳子恒Admin/AdminController/admin视图；数据库与报告共同，各50%；真实Git 1339cac、013e098、37608f1；只有本地Git未配置remote；composer install、php init、php yii migrate、sh scripts/serve.sh；前台8080后台8083；SQLite数据库单独备份。',
'下载页真实截图；既有30项多宽度页面检查记录、分类接口当前核对、12份PDF共27页、六份个人ZIP与PDF一致、13个下载核对；源码、数据库SQL、报告和实验工程可交付；范围为本地课程演示，非真实天文科研数据或线上并发服务；查询结果和留言公开状态由数据库实际驱动。']
rels=['成员属于团队','访客和管理员通过前台及后台共同访问同一数据源','团队介绍先于观测应用，分类联系统计、图表和列表','分类一对多天体；成员一对多观测；天体一对多观测；笔记与标签多对多；模块包含各表','请求依次经控制器、模型、数据库与视图反馈','全部与星云是筛选前后对照；四场记录时长相加为380分钟','提交先于待审，审核通过后公开；审核操作与审计在同一事务','两位成员按相同三项课程要求比较但网页、插件、原型与布局不同','个人维护职责不同，共同任务重叠且工作量各半；Git提交按时间演进','已核对的检查对应可交付材料，范围限定为本地课程演示']
images={1:['deep-field.jpg'],3:['site-home.png','site-team.png','site-atlas.png'],6:['site-atlas.png','site-filter.png'],7:['site-message.png','admin-moderation.png','admin-audit.png'],8:['wang-prototype.jpg','ouyang-prototype.jpg','wang-plugin.png','ouyang-plugin.png'],10:['site-downloads.png']}
spec='''<!-- ppt-master-schema: design-spec/v1 -->
# 天文观测档案课程答辩 - Design Spec

## I. Project Information

| Item | Value |
| --- | --- |
| Project Name | nankai-course-defense |
| Canvas Format | ppt169 1280 × 720 |
| Page Count | 10 |
| Primary Language | zh-CN |
| Target Audience | 互联网数据库开发课程教师与助教 |
| Communication Intent | 通过真实页面、数据关系和业务流程汇报项目与个人实验成果 |
| Desired Audience Outcome | 核对13表、MVC协作、两条业务流程以及两位成员各50%的分工 |
| Core Message / Ask / Action | Yii2 Advanced和SQLite支撑团队主页，查询和公开状态由数据库驱动 |
| Delivery Context | 有主讲的8至10分钟中文课程答辩 |
| Artifact Afterlife | 可编辑课件与逐页中文讲解备注 |
| Reading Mode | balanced |
| Content Strategy | 严格保持用户指定10页顺序；凝练文字，不编造实验和GitHub记录 |
| Design Style | 学术图版：原彩星云封面与浅色证据页 |
| AI Image Acquisition Path | not applicable |
| Generation Mode | continuous |
| Spec Refinement | disabled |
| Speaker Notes | enabled — user delegated recommendation |
| Custom Animations | disabled — delegated restrained presentation policy |
| Narration Audio | disabled — no audio requested |
| Created Date | 2026-11-29 |

## II. Canvas Specification

| Property | Value |
| --- | --- |
| Format | ppt169 |
| Dimensions | 1280 × 720 |
| viewBox | `0 0 1280 720` |
| Margins | 52 px |
| Content Area | x52–1228 y140–652 |

## III. Visual Theme

### Theme Style

- **Mode**: custom
- **Mode References**: briefing
- **Mode Behavior**: 按用户10页主题完整呈现事实，在两条业务演示中解释因果；不重排章节，不制造结论。
- **Visual style**: custom
- **Visual Style References**: editorial
- **Visual Style Behavior**: 暖白纸面、深蓝正文与铜色重点；衬线标题配无衬线正文。细线、开放分栏与清晰图版组织内容，截图保持真实比例，关系图采用独立可编辑节点与连接线。正文页强调投影可读性，封面保留星云原彩。
- **Theme**: 学术图版
- **Tone**: 本科课程答辩，具体、朴素、有证据

### Color Scheme

| Role | HEX | Purpose |
| --- | --- | --- |
| Background | #F8F6F1 | 正文纸面 |
| Secondary background | #EDE9E0 | 分区 |
| Primary | #24364A | 标题与结构 |
| Accent | #A66132 | 重点数字 |
| Secondary accent | #536B7A | 次要关系 |
| Body text | #253244 | 正文 |
| Secondary text | #596575 | 注释 |
| Divider | #D6D0C4 | 分隔线 |

## IV. Typography System

### Font Plan

| Role | Character (Reference) | Primary | English if non-English | Fallback tail |
| --- | --- | --- | --- | --- |
| Title | 学术衬线 | SimSun | Cambria | serif |
| Body | 清晰无衬线 | Microsoft YaHei | Arial | sans-serif |

- **Title stack**: SimSun, Cambria, serif
- **Body stack**: Microsoft YaHei, Arial, sans-serif

### Font Size Hierarchy

| Purpose | Anchor Size (px) |
| --- | ---: |
| Body | 24 |
| Title | 42 |
| Subtitle | 28 |
| Annotation | 18 |
| Data | 48 |
| Code | 20 |
| Cover | 76 |

## V. Layout Principles

### Deck-wide Direction

- **Hierarchy direction**: 主题标题→主要图示或证据→解释与结论
- **Composition tendency**: 依语义变化，照片封面、功能泳道、图版、关系图、请求链、比较与交付
- **Cross-page continuity**: 页码、底部队名、细分隔线持续出现；页面结构随任务改变
- **Spacing posture**: 信息充足，主体区域由图示和证据占据
- **Spacing anchors**: page margin 52; block gap 24; column gutter 32; corner radius 0; body leading 36

## VI. Icon Usage Specification

- **Primary bundled library**: none

| Icon Path | Suitable Scenarios |
| --- | --- |

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Image pattern | Crop Policy | Acquire Via | Status | Reference | text_policy | page_role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
'''
for k,v in assets.items():
 w,h=Image.open(R/v).size
 purpose='原彩星云封面' if k=='deep-field.jpg' else '实际项目或个人实验截图'
 crop='adaptive' if k=='deep-field.jpg' else 'no-crop'
 spec+=f'| {k} | {w}x{h} | {w/h:.4f} | {purpose} | Photography | '+('全幅背景，标题有深色衬底' if crop=='adaptive' else '保留完整截图作为证据图版')+f' | {crop} | user | Existing | {v} | none | '+('hero_page' if crop=='adaptive' else 'local')+' |\n'
spec+='\n## IX. Content Outline\n\n### Part 1: 项目与课程成果\n'
for i,t in enumerate(titles,1):
 spec+=f'\n#### Slide {i:02d} - {t}\n\n- **Audience move**: 了解主题→能够核对本页的实现及材料\n- **Relationships**: {rels[i-1]}\n- **Title**: {t}\n- **Core message**: {contents[i-1]}\n- **Content**: {contents[i-1]}\n'
 if i in images:spec+='- **Images**: '+', '.join(images[i])+'；按证据角色分组\n'
 if i==8:spec+='- **Visualization**: assignment-comparison：三项课程任务与两位成员的对照表\n- **Native-ready**: assignment-comparison=yes\n'
spec+='''
## X. Speaker Notes Requirements

- **Generation**: enabled
- **Filename**: match each SVG filename under notes/
- **Content**: 按最终页面解释实现、证据与范围，不编造验证；资料出处保存在来源目录。
- **Total duration**: 8至10分钟，自然讲解不机械凑字
- **Notes style**: 自然、朴素的本科生书面口语
- **Presentation purpose**: 汇报项目和个人实验的真实完成情况
'''
(P/'design_spec.md').write_text(spec)
lock='''<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: ppt169

## communication
- primary_language: zh-CN
- audience: 互联网数据库开发课程教师与助教
- objective: 通过真实项目和个人实验材料核对13表、MVC、分类查询、审核与各50%分工
- core_message: Yii2和SQLite驱动可维护的团队主页
- consumption_mode: balanced

## mode
- mode: custom
- mode_references: briefing
- mode_behavior: 保持用户10页主题，完整呈现事实，业务流程解释因果

## visual_style
- visual_style: custom
- visual_style_references: editorial
- visual_style_behavior: 暖白纸面与深蓝文字，铜色重点，衬线标题配无衬线正文；细线与开放分栏构成学术图版，截图保持真实比例

## colors
- background: #F8F6F1
- secondary_background: #EDE9E0
- primary: #24364A
- accent: #A66132
- secondary_accent: #536B7A
- body_text: #253244
- secondary_text: #596575
- divider: #D6D0C4

## typography
- font_family: Microsoft YaHei, Arial, sans-serif
- body_family: Microsoft YaHei, Arial, sans-serif
- title_family: SimSun, Cambria, serif
- body: 24
- title: 42
- subtitle: 28
- annotation: 18
- data: 48
- code: 20
- cover: 76

## icons
- library: none
- inventory: none

## page_rhythm
'''
for i in range(1,11):lock+=f'- P{i:02d}: '+('anchor' if i in [1,10] else 'dense')+'\n'
lock+='\n## pptx_structure\n- mode: flat\n\n## images\n'
for i,k in enumerate(assets):lock+=f'- asset{i+1:02d}: images/{k} | source=user | crop='+('adaptive' if k=='deep-field.jpg' else 'no-crop')+'\n'
lock+='''
## forbidden
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
'''
(P/'spec_lock.md').write_text(lock)
for k,v in assets.items():shutil.copy2(R/v,P/'images'/k)
directions=[{'name':'学术图版','mode':'按主题汇报，业务流程解释因果','style':'暖白纸、深蓝正文、铜色重点，衬线与无衬线对照，开放分栏和细规则','rendering':'自然摄影与忠实数字截图，细节保持清晰，平面呈现，不重绘实验界面','selected':True,'reason':'适合教室投影并容纳13表关系和真实截图'}, {'name':'深色观测手册','mode':'同一主题顺序，突出两次演示','style':'深蓝底、浅灰大字，宽图版与线框关系','rendering':'原彩星云与暗色截图，真实平面影像，无拟物纹理','selected':False,'reason':'与站点相近，但教室投影中细字和暗图较弱'}, {'name':'研究海报','mode':'十页主题各以图与结论呈现','style':'白底黑字，紧密网格，靛蓝大号编号与双栏证据','rendering':'精确截图和真实照片，清晰边缘，无额外立体材质','selected':False,'reason':'更适合近距离阅读，密度不利于口头答辩'}]
(P/'analysis/design_directions.json').write_text(json.dumps(directions,ensure_ascii=False,indent=2))
with (P/'validation/workflow.log').open('a') as f:f.write('\n2026-11-29 User approved recommendation and delegated all subsequent design choices. Free design; no UI receipt fabricated. Selected academic editorial direction from three complete candidates.\n')
print(P)
