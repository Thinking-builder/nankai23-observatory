# 欧阳子恒 · 个人作业二

原生工程：axure/自习室座位预约.rp。使用已激活的Axure RP 11打开，Pages中包含桌面交互页与390px移动布局稿。文字、输入框、列表、按钮和动态面板均可编辑。

## 运行

在本目录打开终端运行 `python3 -m http.server 8092 --bind 127.0.0.1`，再用Chrome访问 `http://127.0.0.1:8092/axure-html/start.html`。在页面导航中选择桌面页进行交互。请保留整个axure-html目录。通过HTTP预览不需要Chrome的本地文件访问扩展。390px页为单独布局稿，不是自动响应式断点。

## 文件说明

- 报告.pdf：三页说明性报告。
- axure/：原生.rp与补充的控件交互JSON源。
- axure-html/：通过Axure“Generate HTML Files”本地发布的原型。
- evidence/：原生编辑器、浏览器交互、移动布局、官方模板截图。
- 模板选型.md、模板来源.json、templates/：两套模板的用途、取舍、链接与许可说明。模板为个人选型建议，未安装到团队站点。

## 制作与验证

控件与交互初稿使用MIT开源return_rp 1.4.5原生文件编译器辅助生成，随后在官方Axure RP 11（11.0.0.4150）中打开检查、保存并导出HTML。JSON是辅助源，.rp才是Axure原生工程；HTML由Axure发布，未使用第三方编译器的HTML模拟预览作为交付。示例数据只用于课程设计，不产生真实报名或预约。验证日期：2026-11-29。
