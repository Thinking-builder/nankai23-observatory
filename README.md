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

自定义 PHP 路径可设置 PHP_BIN。当前机器可使用 `PHP_BIN="$PWD/runtime/php-conda/bin/php" sh scripts/serve.sh`。Windows 可运行 `powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1` 完成依赖、初始化、建库、管理员创建和启动，重复运行使用 scripts/serve.ps1。

主站为 http://127.0.0.1:8080/，后台为 http://127.0.0.1:8083/admin，原 /admin 路径自动跳转。实验为 /lab 和 /lab?variant=queue，作业下载为 /downloads。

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
| runtime/ | 构建环境、迁移前数据库备份和临时验收产物 |

Yii 数据库组件启用外键与超时等待。新环境的 `yii migrate` 建立 13 张业务表及演示记录，已有库会先核对结构，再记入迁移历史，业务记录保持原值。迁移历史使用额外的 migration 表。数据库路径可通过 OBS_DATABASE 覆盖，默认配置位于 common/config/main-local.php。

开发环境提供本机 Gii（/gii）和 Debug（/debug）。设置 OBS_DEBUG_TOOLBAR=1 可显示调试工具栏。生产环境不加载这两个模块。前后台端口可通过 OBS_FRONTEND_PORT、OBS_BACKEND_PORT 调整，跨应用链接可用 OBS_FRONTEND_URL、OBS_BACKEND_URL 配置。

## 个人作业和文档

WordPress 独立使用 8081 与 8082。欧阳子恒版安装入口为 coursework/personal/欧阳子恒/03/setup-wordpress.ps1，王雨萌版为 coursework/personal/王雨萌/03/setup-wordpress.ps1。各自安装到独立目录和数据库。

```sh
python -m pip install -r scripts/requirements.txt
python -m playwright install chromium
python scripts/package.py
```

各项报告 PDF 位于 coursework/personal/姓名/01–03/报告.pdf。个人 ZIP 在 data/personal，每人合集在 runtime/个人作业。团队 PDF、展示文件与录屏在 data/team。打包会按 data/identity.json 生成学号及姓名文件名，并同步更新站点下载清单。

讲义中的表前缀、关系、状态和日期设计在 data/install.sql 中保留。Yii2 MVC、前后台布局、资产管理、CSRF、身份认证、日志和 Migration 已接入。成员实际编写的文件及工作量需由本人核实，避免把维护分工当成个人创作记录。

## 素材

首屏和 WordPress 主题使用 NASA 的 M42 猎户座大星云影像，署名 NASA、ESA、M. Robberto（STScI/ESA）和 Hubble Space Telescope Orion Treasury Project Team。影像来源为 https://science.nasa.gov/image-detail/orion-nebula-xlarge_web/ 。jQuery 保留 MIT 许可头，Yii2 依赖及许可证由 Composer 管理。
