# 欧阳子恒 · 个人作业1

外部网页：https://jsonplaceholder.typicode.com/
Chrome扩展：接口响应对照器，Manifest V3，版本2.0.0。

## 安装与复现

1. 解压插件/extension.zip，在Google Chrome打开chrome://extensions，启用开发者模式，点击“加载已解压的扩展程序”，选择含manifest.json的目录。源码目录直接使用extension即可。
2. 打开上述真实外部网站，点击工具栏扩展图标。只在这个网站启用操作；浏览器内部页与其他网站禁用。
3. 分别点击GET和POST，对照200/201及响应；重开查看上次记录，再清空。POST是模拟创建，非持久写入。
4. 在扩展弹窗点击“启动jQuery实验”对应按钮，回到原网页操作插入的按钮，比较前后状态并再次还原。实验为本人添加、运行在真实外部网页的DOM上，非原站自带功能。
5. HTTP请求独立复现：打开Chrome DevTools的Sources→Snippets，将实验/http-requests.js（源码位置experiment/http-requests.js）作为代码片段运行，在Network与Console查看真实请求。httpbin的POST另外由原生Submit order表单按钮提交，使用Demo Student等演示输入。JSONPlaceholder片段分别发GET和POST。

## 提交内容

报告.pdf为三页说明。插件压缩包含完整manifest、界面、功能代码、本地jQuery3.7.1与MIT许可证。实验目录保留请求脚本与jQuery事件代码；证据目录保存Chrome实际请求/响应文本、JSON、脱敏HAR、网页前后状态、扩展管理页与验证摘要。HTTP请求正文、响应和状态应以当次实际结果为准；公共服务不可用时应保留真实错误，不使用本地天文项目冒充。

## 证据说明

采集日期：2026-11-29。浏览器：Google Chrome/158.0.8127.88。请求记录去除了Cookie、认证字段和回显的客户端IP，完整HTTP业务字段保留。示例中的姓名、电话、邮箱均为演示值，不是真实订单或投稿。扩展仅本地开发加载，没有发布到Chrome商店。原始未脱敏HAR只存在被Git忽略的runtime中，不进入提交包。

在项目仓库重新采集：python scripts/capture_assignment_one.py --owner 欧阳子恒
定向重建：python scripts/package.py --personal-only --assignment 1

本实验不使用localhost、/lab或天文站点接口；其他个人作业保持独立。

HAR中还包含故意断网测试：失败条目的-1是录制器表示“未收到HTTP响应”的标记，不是HTTP状态码，不能与200/201混淆。
