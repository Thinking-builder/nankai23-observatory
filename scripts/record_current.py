"""Record the current site with local macOS Chinese narration (no live DB writes)."""
from pathlib import Path
from tempfile import TemporaryDirectory
from capture_assignment_one import ChromeExperiment, fill_form
import json
import os
import secrets
import sqlite3
import subprocess
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
PHP=os.environ.get('PHP_BIN',next((str(p) for p in [ROOT/'runtime/php-conda/bin/php', ROOT/'runtime/php/php.exe'] if p.exists()), 'php'))
WORK=ROOT/'runtime/current-recording'

def run():
    WORK.mkdir(parents=True,exist_ok=True)
    voices={}
    for n,text in enumerate(['这是南开二三级老兵的天文观测档案。当前页面保留原彩星云，标题和正文使用手写字体。它是一套有独立前台和后台的课程团队网站。', '真实团队由王雨萌和欧阳子恒组成。王雨萌是组长，负责前台和项目统筹；欧阳子恒负责后台、数据库与部署维护。两人共同完成数据库和报告，工作量各占一半。', '观测台按类别查询数据库。选择星云后，结果变为两个目标、四场记录和三百八十分钟。柱形可以查看对应日期。这里的初始观测与笔记都是课程演示数据。', '管理后台可以编辑团队与成员资料。信息发布保留草稿和公开状态，访客留言先审核后公开，观测登记会进入前台统计。这段演示使用数据库副本，避免改动主站内容。', '后台按维护任务设置入口。这里展示留言审核和状态选择，管理操作可以从审计记录回查。', '欧阳子恒在外部网站JSONPlaceholder研究查询和提交请求。页面上的捷奎瑞按钮折叠代码示例，配套的Chrome插件分别对照真实响应。提交接口是模拟创建，不会永久保存文章。', '王雨萌使用另一个外部网站httpbin研究表单请求。捷奎瑞按钮显示填写摘要，Chrome草稿助手保存并恢复本机字段，恢复不会自动提交。两人的网页和插件均不相同。', '这是欧阳子恒单独安装的WordPress时角观测日志，启用数据库模块与自定义主题，展示三篇示例文章。', '这是王雨萌的巡夜准备手册，使用另一套布局与独立数据库，按出发前、到达后和收工后组织准备事项。', '最后是课程交付。下载页按姓名区分六份个人作业，并集中提供团队报告、项目展示和录屏。报告已替换为当前截图，代码版本保存在本地Git，尚未推送GitHub。'],1):
        txt=WORK/f'{n:02}.txt';wav=WORK/f'{n:02}.aiff';txt.write_text(text)
        subprocess.run(['say','-v','Tingting','-r','200','-f',str(txt),'-o',str(wav)],check=True)
        duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(wav)],text=True))
        voices[text]=(wav,duration)
    database=WORK/'observatory.sqlite'
    with sqlite3.connect(ROOT/'local/observatory.sqlite') as src,sqlite3.connect(database) as dst:src.backup(dst)
    env=os.environ.copy();password=secrets.token_hex(24)
    env.update(OBS_DATABASE=str(database),OBS_ADMIN_PASSWORD=password,OBS_FRONTEND_URL='http://127.0.0.1:8080/',OBS_BACKEND_URL='http://127.0.0.1:8093/admin')
    subprocess.run([PHP,'yii','admin/create','observer'],cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL)
    with (WORK/'server.log').open('ab') as log:
        server=subprocess.Popen([PHP,'-S','127.0.0.1:8093','-t','backend/web','backend/web/router.php'],cwd=ROOT,env=env,stdout=log,stderr=log)
        try:
            with sync_playwright() as pw:
                profile=TemporaryDirectory()
                ctx=pw.chromium.launch_persistent_context(profile.name,channel='chrome',headless=True,ignore_default_args=['--disable-extensions'],args=['--enable-unsafe-extension-debugging'],viewport={'width':1280,'height':720},record_video_dir=WORK/'raw',record_video_size={'width':1280,'height':720},reduced_motion='reduce')
                browser=ctx.browser.new_browser_cdp_session()
                tabid=browser.send('Target.createTarget',{'url':'about:blank','forTab':True})['targetId']
                ctx.pages[0].wait_for_timeout(200)
                p=ctx.pages[-1];audio=[];steps=[]
                def step(text,action):
                    wav,duration=voices[text]
                    # The browser recording includes the measured time spent in real navigation/actions.
                    start=p.evaluate('Date.now()') if not p.is_closed() else 0
                    action();p.evaluate('document.fonts.ready')
                    elapsed=max(0,(p.evaluate('Date.now()')-start)/1000)
                    p.wait_for_timeout(max(0,duration+0.7-elapsed)*1000)
                    audio.append(wav);steps.append({'text':text,'duration':max(duration+0.7,elapsed)})
                step('这是南开二三级老兵的天文观测档案。当前页面保留原彩星云，标题和正文使用手写字体。它是一套有独立前台和后台的课程团队网站。',lambda:p.goto('http://127.0.0.1:8080/'))
                step('真实团队由王雨萌和欧阳子恒组成。王雨萌是组长，负责前台和项目统筹；欧阳子恒负责后台、数据库与部署维护。两人共同完成数据库和报告，工作量各占一半。',lambda:p.locator('#team').scroll_into_view_if_needed())
                def atlas():
                    p.locator('#atlas').scroll_into_view_if_needed();p.get_by_role('button',name='星云',exact=True).click();p.locator('.bar').last.click()
                step('观测台按类别查询数据库。选择星云后，结果变为两个目标、四场记录和三百八十分钟。柱形可以查看对应日期。这里的初始观测与笔记都是课程演示数据。',atlas)
                def admin():
                    p.goto('http://127.0.0.1:8093/admin');p.get_by_label('用户名').fill('observer');p.get_by_label('密码').fill(password);p.get_by_role('button',name='登录').click()
                step('管理后台可以编辑团队与成员资料。信息发布保留草稿和公开状态，访客留言先审核后公开，观测登记会进入前台统计。这段演示使用数据库副本，避免改动主站内容。',admin)
                step('后台按维护任务设置入口。这里展示留言审核和状态选择，管理操作可以从审计记录回查。',lambda:p.get_by_role('link',name='留言审核').click())
                def lab():
                    e=ChromeExperiment(ctx,'欧阳子恒',existing_page=p,existing_tabid=tabid)
                    p.evaluate((e.base/'experiment/http-requests.js').read_text())
                    e.open_popup();e.click('#experiment');e.wait("document.querySelector('#status').textContent.includes('已启动')");e.close_popup()
                    p.locator('#cw-oy-experiment').scroll_into_view_if_needed();p.locator('#cw-code-toggle').click()
                step('欧阳子恒在外部网站JSONPlaceholder研究查询和提交请求。页面上的捷奎瑞按钮折叠代码示例，配套的Chrome插件分别对照真实响应。提交接口是模拟创建，不会永久保存文章。',lab)
                def queue():
                    e=ChromeExperiment(ctx,'王雨萌',existing_page=p,existing_tabid=tabid);fill_form(p)
                    p.evaluate((e.base/'experiment/http-requests.js').read_text())
                    e.open_popup();e.click('#save');e.wait("document.querySelector('#status').textContent.includes('已保存')")
                    e.click('#experiment');e.wait("document.querySelector('#status').textContent.includes('已启动')");e.close_popup()
                    p.locator('#cw-summary-toggle').click()
                step('王雨萌使用另一个外部网站httpbin研究表单请求。捷奎瑞按钮显示填写摘要，Chrome草稿助手保存并恢复本机字段，恢复不会自动提交。两人的网页和插件均不相同。',queue)
                step('这是欧阳子恒单独安装的WordPress时角观测日志，启用数据库模块与自定义主题，展示三篇示例文章。',lambda:p.goto('http://127.0.0.1:8081/'))
                step('这是王雨萌的巡夜准备手册，使用另一套布局与独立数据库，按出发前、到达后和收工后组织准备事项。',lambda:p.goto('http://127.0.0.1:8082/'))
                step('最后是课程交付。下载页按姓名区分六份个人作业，并集中提供团队报告、项目展示和录屏。报告已替换为当前截图，代码版本保存在本地Git，尚未推送GitHub。',lambda:p.goto('http://127.0.0.1:8080/downloads'))
                raw=p.video.path();ctx.close();profile.cleanup()
            # Narration is padded to each demonstrated segment. Visual frames are the actual browser recording.
            ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
            pads=[]
            for i,(a,s) in enumerate(zip(audio,steps)):
                out=WORK/f'{i:02}.wav';subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(a),'-af','apad','-t',str(s['duration']),str(out)],check=True);pads.append(out)
            listing=WORK/'audio.txt';listing.write_text('\n'.join("file '"+x.name+"'" for x in pads))
            narration=WORK/'narration.wav';subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),str(narration)],check=True)
            subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(raw),'-i',str(narration),'-c:v','libx264','-preset','fast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-shortest','-movflags','+faststart',str(ROOT/'runtime/demo.mp4')],check=True)
            (WORK/'steps.json').write_text(json.dumps(steps,ensure_ascii=False,indent=2))
            print('Current browser walkthrough recorded with Chinese narration.')
        finally:
            server.terminate();server.wait(timeout=5)

if __name__=='__main__':run()
