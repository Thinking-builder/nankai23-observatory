# 天文观测档案

互联网数据库开发课程作业。公开站点展示团队成员、天体目录、动态观测图表、公开笔记和访客留言，后台可维护团队信息、发布笔记、审核留言、登记观测。

## 启动

在项目根目录打开 PowerShell。

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

脚本使用现有 PHP，或下载便携 PHP 8.4 x64，随后提示创建本地管理员并启动站点。公开站点为 <http://127.0.0.1:8080/>，后台为 <http://127.0.0.1:8080/admin>，实验为 <http://127.0.0.1:8080/lab>，交付文件为 <http://127.0.0.1:8080/downloads>。重复启动可直接运行 `powershell -ExecutionPolicy Bypass -File .\scripts\serve.ps1`。退出服务时按 Ctrl+C。

WordPress 个人作业使用独立服务和数据库。

```powershell
powershell -ExecutionPolicy Bypass -File .\coursework\personal\03\setup-wordpress.ps1
```

WordPress 地址为 <http://127.0.0.1:8081/>，后台账号为 `journal`，密码在首次运行时输入。

## 文件布局

| 路径 | 内容 |
| --- | --- |
| `public/` | HTTP 入口、路由和静态资源 |
| `app/models/` | 前后台数据库查询及事务 |
| `app/controllers/` | HTTP 请求、权限和表单验证 |
| `app/views/` | 前台、后台、共享布局 |
| `data/install.sql` | 13 个关系表和演示数据 |
| `data/personal/` | 三项个人作业 ZIP |
| `data/team/` | 五份团队 PDF、展示 PPTX 和录屏 |
| `coursework/` | 个人作业代码、证据、团队文档源文件 |
| `scripts/` | 部署、构建和演示脚本 |
| `local/`、`runtime/` | 本地数据库、PHP、WordPress 和构建工具 |

## 填写身份与更新产物

`data/identity.json` 的 `team`、`members[].name`、`student_id`、`role`、`contribution` 均预留给最终提交信息。多人时为每位成员分别增加一项。演示站点的人物和观测记录用于展示功能。

```powershell
python -m pip install -r scripts/requirements.txt
python scripts/package.py
```

修改身份后重新运行打包命令，生成团队文档、演示 PPT、个人 ZIP 与网页下载清单。请在提交前核实每位组员对应的 Model、View、Controller 文件及工作量。历史提交使用本机 Git 配置。

## 课程实现

按照讲义 L5 的“前缀_模块_实体”、状态字段、日期和关系设计建表，使用 L6 的 Model、View、Controller 和独立前后台布局。项目使用原生 PHP MVC、PDO 与 SQLite，课程示例中的 Yii2 用于理解分层与请求调试。运行环境和恢复步骤见部署文档。演示数据为课程示例。

## 素材

首屏和 WordPress 主题使用 NASA 发布的 M42 猎户座大星云影像。图像署名为 NASA、ESA、M. Robberto（STScI/ESA）和 Hubble Space Telescope Orion Treasury Project Team。[影像原页](https://science.nasa.gov/image-detail/orion-nebula-xlarge_web/)

jQuery 3.7.1 最小化发行文件包含其 MIT 许可头。页面结构参考 [Bootstrap Album](https://getbootstrap.com/docs/5.3/examples/album/) 和 [Tabler 左侧导航布局](https://tabler.io/admin-template)。
