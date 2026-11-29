<!-- ppt-master-schema: design-spec/v1 -->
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
| deep-field.jpg | 1280x1280 | 1.0000 | 原彩星云封面 | Photography | 全幅背景，标题有深色衬底 | adaptive | user | Existing | frontend/web/assets/img/deep-field.jpg | none | hero_page |
| site-home.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/site-home.png | none | local |
| site-team.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/site-team.png | none | local |
| site-atlas.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/site-atlas.png | none | local |
| site-filter.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/site-filter.png | none | local |
| site-message.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/site-message.png | none | local |
| site-downloads.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/site-downloads.png | none | local |
| admin-moderation.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/admin-moderation.png | none | local |
| admin-audit.png | 1280x780 | 1.6410 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/evidence/admin-audit.png | none | local |
| wang-prototype.jpg | 1351x768 | 1.7591 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/personal/王雨萌/02/evidence/wang-initial.png | none | local |
| ouyang-prototype.jpg | 1351x768 | 1.7591 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/personal/欧阳子恒/02/evidence/ouyang-initial.png | none | local |
| wang-plugin.png | 390x300 | 1.3000 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/personal/王雨萌/01/evidence/extension-restored-focus.png | none | local |
| ouyang-plugin.png | 390x739 | 0.5277 | 实际项目或个人实验截图 | Photography | 保留完整截图作为证据图版 | no-crop | user | Existing | coursework/personal/欧阳子恒/01/evidence/extension-comparison.png | none | local |

## IX. Content Outline

### Part 1: 项目与课程成果

#### Slide 01 - 天文观测档案

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 成员属于团队
- **Title**: 天文观测档案
- **Core message**: 天文观测档案；南开23级老兵；组长王雨萌 2311819，组员欧阳子恒 2313212；当前原彩星云背景。
- **Content**: 天文观测档案；南开23级老兵；组长王雨萌 2311819，组员欧阳子恒 2313212；当前原彩星云背景。
- **Images**: deep-field.jpg；按证据角色分组

#### Slide 02 - 项目目标与完成情况

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 访客和管理员通过前台及后台共同访问同一数据源
- **Title**: 项目目标与完成情况
- **Core message**: 访客：认识团队、查询观测、阅读笔记、提交留言；管理员：维护资料、发布内容、审核留言、登记观测；Yii2 Advanced与SQLite统一支持。
- **Content**: 访客：认识团队、查询观测、阅读笔记、提交留言；管理员：维护资料、发布内容、审核留言、登记观测；Yii2 Advanced与SQLite统一支持。

#### Slide 03 - 前台的主要设计

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 团队介绍先于观测应用，分类联系统计、图表和列表
- **Title**: 前台的主要设计
- **Core message**: 首页、成员区、观测区三张真实页面局部；先介绍真实团队再展示数据；分类统一联动统计、图表和目标列表；图表支持指针与键盘焦点。
- **Content**: 首页、成员区、观测区三张真实页面局部；先介绍真实团队再展示数据；分类统一联动统计、图表和目标列表；图表支持指针与键盘焦点。
- **Images**: site-home.png, site-team.png, site-atlas.png；按证据角色分组

#### Slide 04 - 数据库设计

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 分类一对多天体；成员一对多观测；天体一对多观测；笔记与标签多对多；模块包含各表
- **Title**: 数据库设计
- **Core message**: 13张业务表分为团队4、观测3、内容4、管理2；成员—观测—天体，分类—天体；成员—笔记，笔记—关联表—标签；管理员—审计记录。
- **Content**: 13张业务表分为团队4、观测3、内容4、管理2；成员—观测—天体，分类—天体；成员—笔记，笔记—关联表—标签；管理员—审计记录。

#### Slide 05 - Yii2与MVC实现

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 请求依次经控制器、模型、数据库与视图反馈
- **Title**: Yii2与MVC实现
- **Core message**: 浏览器GET /atlas?category=1 → SiteController::actionAtlas → Portal::atlas → SQLite → JSON → atlas.js更新视图；实际frontend/controllers、common/models、frontend/views/site、frontend/web/assets目录和后台对应文件。
- **Content**: 浏览器GET /atlas?category=1 → SiteController::actionAtlas → Portal::atlas → SQLite → JSON → atlas.js更新视图；实际frontend/controllers、common/models、frontend/views/site、frontend/web/assets目录和后台对应文件。

#### Slide 06 - 核心演示一：分类查询

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 全部与星云是筛选前后对照；四场记录时长相加为380分钟
- **Title**: 核心演示一：分类查询
- **Core message**: 全部6目标12场990分钟，星云2目标4场380分钟；2为M42和M8，4为记录条数，380为时长求和；70+65+115+130=380；同一分类条件驱动统计、历史及目录；示例数据用于课程演示。
- **Content**: 全部6目标12场990分钟，星云2目标4场380分钟；2为M42和M8，4为记录条数，380为时长求和；70+65+115+130=380；同一分类条件驱动统计、历史及目录；示例数据用于课程演示。
- **Images**: site-atlas.png, site-filter.png；按证据角色分组

#### Slide 07 - 核心演示二：留言审核

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 提交先于待审，审核通过后公开；审核操作与审计在同一事务
- **Title**: 核心演示二：留言审核
- **Core message**: 访客提交POST，记录默认pending；后台审核approved；前台仅查询approved；修改与审计在同一事务，失败回滚；真实留言、审核、日志截图；后台访问控制与CSRF。
- **Content**: 访客提交POST，记录默认pending；后台审核approved；前台仅查询approved；修改与审计在同一事务，失败回滚；真实留言、审核、日志截图；后台访问控制与CSRF。
- **Images**: site-message.png, admin-moderation.png, admin-audit.png；按证据角色分组

#### Slide 08 - 两人的个人作业

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 两位成员按相同三项课程要求比较但网页、插件、原型与布局不同
- **Title**: 两人的个人作业
- **Core message**: 对照两人三项个人作业：王雨萌httpbin表单请求、jQuery摘要、Chrome表单草稿插件；欧阳子恒JSONPlaceholder请求、jQuery代码折叠、Chrome响应对照插件；王雨萌读书会报名Axure原型与Blog/Dashboard模板；欧阳子恒自习座位预约Axure原型与Album/Tabler模板；WordPress巡夜准备手册与时角观测日志；JSONPlaceholder POST为模拟成功不持久化；移动原型为静态布局。
- **Content**: 对照两人三项个人作业：王雨萌httpbin表单请求、jQuery摘要、Chrome表单草稿插件；欧阳子恒JSONPlaceholder请求、jQuery代码折叠、Chrome响应对照插件；王雨萌读书会报名Axure原型与Blog/Dashboard模板；欧阳子恒自习座位预约Axure原型与Album/Tabler模板；WordPress巡夜准备手册与时角观测日志；JSONPlaceholder POST为模拟成功不持久化；移动原型为静态布局。
- **Images**: wang-prototype.jpg, ouyang-prototype.jpg, wang-plugin.png, ouyang-plugin.png；按证据角色分组
- **Visualization**: assignment-comparison：三项课程任务与两位成员的对照表
- **Native-ready**: assignment-comparison=yes

#### Slide 09 - 分工、版本与部署

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 个人维护职责不同，共同任务重叠且工作量各半；Git提交按时间演进
- **Title**: 分工、版本与部署
- **Core message**: 王雨萌Portal/SiteController/site视图，欧阳子恒Admin/AdminController/admin视图；数据库与报告共同，各50%；真实Git 1339cac、013e098、37608f1；只有本地Git未配置remote；composer install、php init、php yii migrate、sh scripts/serve.sh；前台8080后台8083；SQLite数据库单独备份。
- **Content**: 王雨萌Portal/SiteController/site视图，欧阳子恒Admin/AdminController/admin视图；数据库与报告共同，各50%；真实Git 1339cac、013e098、37608f1；只有本地Git未配置remote；composer install、php init、php yii migrate、sh scripts/serve.sh；前台8080后台8083；SQLite数据库单独备份。

#### Slide 10 - 验证结果与交付

- **Audience move**: 了解主题→能够核对本页的实现及材料
- **Relationships**: 已核对的检查对应可交付材料，范围限定为本地课程演示
- **Title**: 验证结果与交付
- **Core message**: 下载页真实截图；既有30项多宽度页面检查记录、分类接口当前核对、12份PDF共27页、六份个人ZIP与PDF一致、13个下载核对；源码、数据库SQL、报告和实验工程可交付；范围为本地课程演示，非真实天文科研数据或线上并发服务；查询结果和留言公开状态由数据库实际驱动。
- **Content**: 下载页真实截图；既有30项多宽度页面检查记录、分类接口当前核对、12份PDF共27页、六份个人ZIP与PDF一致、13个下载核对；源码、数据库SQL、报告和实验工程可交付；范围为本地课程演示，非真实天文科研数据或线上并发服务；查询结果和留言公开状态由数据库实际驱动。
- **Images**: site-downloads.png；按证据角色分组

- **Visualization**: verification-results：各项交付检查结果的记录表
- **Native-ready**: verification-results=yes

## X. Speaker Notes Requirements

- **Generation**: enabled
- **Filename**: match each SVG filename under notes/
- **Content**: 按最终页面解释实现、证据与范围，不编造验证；资料出处保存在来源目录。
- **Total duration**: 8至10分钟，自然讲解不机械凑字
- **Notes style**: 自然、朴素的本科生书面口语
- **Presentation purpose**: 汇报项目和个人实验的真实完成情况
