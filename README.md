# 天文观测档案

南开23级老兵的互联网数据库开发课程项目。组长王雨萌（2311819），组员欧阳子恒（2313212）。

项目使用 Yii2 2.0.55 的 Advanced 前后台结构、SQLite 与原有页面样式。迁移前的完整版本为 Git 提交 8c6905b，本次迁移位于 migration/yii2-advanced 分支。

## 启动

准备 PHP 8.2 以上版本及 PDO SQLite、mbstring、intl、DOM、cURL 扩展，并安装 Composer。本次已在 macOS PHP 8.5 上运行验证。

```sh
composer install --prefer-dist
php init --env=Development
php yii migrate --interactive=0
sh scripts/serve.sh
```

启动脚本优先使用 PHP_BIN，其次使用系统 PHP；本机没有系统 PHP 时，会自动使用 runtime/php-conda/bin/php，直接执行 `sh scripts/serve.sh` 即可。Windows 可运行 `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1` 完成依赖、初始化、建库、管理员创建和启动，重复运行使用 scripts/serve.ps1。

主站为 http://127.0.0.1:8080/，后台为 http://127.0.0.1:8083/admin，原 /admin 路径自动跳转。项目交互示例（非个人作业一）为 /lab 和 /lab?variant=queue，作业下载为 /downloads。

首次创建管理员时，在当前终端设置 OBS_ADMIN_PASSWORD，然后运行 `php yii admin/create 用户名`，完成后清除变量。已有账号的密码哈希和业务数据可直接沿用。初始化会生成本机 Cookie 签名密钥，运行 `php init --env=Production` 可切换生产环境。

## Yii2 结构

| 目录 | 内容 |
| --- | --- |
| common/config/ | 数据库、会话、身份、日志与本机配置 |
| common/models/ | Portal、Admin 查询和事务，User ActiveRecord 身份 |
| frontend/ | 公开控制器、视图、AssetBundle 与 web 入口 |
| backend/ | 后台控制器、登录表单、视图、AssetBundle 与 web 入口 |
| console/ | 数据库 Migration 和管理员创建命令 |
| data/ | install.sql、团队 PDF、个人 ZIP 与下载清单 |
| coursework/personal/ | 按姓名保存实验、证据、Markdown 源稿及 PDF |
| coursework/team/ | 五份团队文档源稿与任务看板 |
| local/ | 本机数据库与环境配置，排除于版本控制 |
| runtime/ | 本机 PHP、报告构建环境、两个 WordPress 站点；维护检查记录位于 maintenance/ |

Yii 数据库组件启用外键与超时等待。新环境的 `yii migrate` 建立 13 张业务表及演示记录，已有库会先核对结构，再记入迁移历史，业务记录保持原值。迁移历史使用额外的 migration 表。数据库路径可通过 OBS_DATABASE 覆盖，默认配置位于 common/config/main-local.php。

开发环境提供本机 Gii（/gii）和 Debug（/debug）。设置 OBS_DEBUG_TOOLBAR=1 可显示调试工具栏。生产环境不加载这两个模块。前后台端口可通过 OBS_FRONTEND_PORT、OBS_BACKEND_PORT 调整，跨应用链接可用 OBS_FRONTEND_URL、OBS_BACKEND_URL 配置。

## 个人作业和文档

WordPress 独立使用 8081 与 8082。欧阳子恒版安装入口为 coursework/personal/欧阳子恒/03/setup-wordpress.ps1，王雨萌版为 coursework/personal/王雨萌/03/setup-wordpress.ps1。各自安装到独立目录和数据库。

```sh
python -m pip install -r scripts/requirements.txt
python -m playwright install chromium
python scripts/package.py
```

界面更新后，先运行 `python scripts/refresh_evidence.py` 重新采集团队/原型/WordPress截图；另运行 `python scripts/capture_assignment_one.py` 采集两人的外部网页与Google Chrome扩展证据，再打包。截图后台流程使用独立数据库副本；本机 WordPress 8081/8082 需先运行。正式提交的源码无需包含 runtime 中的账号或构建缓存。

各项报告 PDF 位于 coursework/personal/姓名/01–03/报告.pdf，个人 ZIP 在 data/personal。团队六份 PDF、答辩 PPTX 与录屏在 data/team。PPT 制作源文件、图片及讲解备注在 coursework/presentation。打包时会重新生成 runtime/个人作业 中的临时合集，并按 data/identity.json 同步更新站点下载清单。

当前网站入口为 frontend/web 与 backend/web。已移除迁移前的 public 重复入口及素材副本；字体重建只写入 frontend/web/assets/fonts。旧版 PPT 和录屏生成器已删除，当前讲解视频生成脚本为 scripts/record_current.py。正式源码、截图证据、Axure 工程、浏览器插件、WordPress 主题及交付文件均保留；可重建的缓存、草稿和安装包无需纳入提交。

讲义中的表前缀、关系、状态和日期设计在 data/install.sql 中保留。Yii2 MVC、前后台布局、资产管理、CSRF、身份认证、日志和 Migration 已接入。成员已确认：王雨萌负责前台 Portal / SiteController / site 视图；欧阳子恒负责后台 Admin / AdminController / admin 视图。数据库与报告共同完成，工作量各50%。课程要求逐项核对见 coursework/课程要求核对.md。

## 素材

首屏和 WordPress 主题使用 NASA 的 M42 猎户座大星云影像，署名 NASA、ESA、M. Robberto（STScI/ESA）和 Hubble Space Telescope Orion Treasury Project Team。影像来源为 https://science.nasa.gov/image-detail/orion-nebula-xlarge_web/ 。jQuery 保留 MIT 许可头，Yii2 依赖及许可证由 Composer 管理。


个人作业一使用两个不同外部网站：王雨萌为httpbin表单、jQuery摘要与Chrome表单草稿助手；欧阳子恒为JSONPlaceholder、jQuery示例折叠与Chrome接口响应对照器。每人01目录有独立证据、复现说明和Manifest V3源码。本地jQuery及MIT许可随扩展提交。仅重建作业一使用 `python scripts/package.py --personal-only --assignment 1`，不会重写作业二、三。关联团队报告使用 `python scripts/package.py --team-docs 实现文档 项目展示` 定向构建。
