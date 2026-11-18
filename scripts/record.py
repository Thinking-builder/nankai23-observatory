"""Record the actual browser demo and add local Chinese speech narration."""
from pathlib import Path
import os
import subprocess
import wave

import imageio_ffmpeg
from playwright.sync_api import expect, sync_playwright

from capture import EDGE, ROOT, SITE, WORDPRESS

WORK = ROOT / "runtime" / "recording"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 12


def encode(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


class Recorder:
    def __init__(self, page):
        self.page = page
        self.clips = []

    def stills(self, directory, start, seconds):
        for index in range(start, start + round(seconds * FPS)):
            self.page.screenshot(path=directory / f"{index:04}.jpg", type="jpeg", quality=80)
        return start + round(seconds * FPS)

    def clip(self, caption, speech, first, second=None):
        number = len(self.clips) + 1
        directory = WORK / f"{number:02}"
        directory.mkdir(parents=True, exist_ok=True)
        script = directory / "narration.txt"
        audio = directory / "narration.wav"
        script.write_text(speech, encoding="utf-8")
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "scripts/narrate.ps1"),
                        "-Text", str(script), "-Audio", str(audio)], check=True)
        with wave.open(str(audio), "rb") as voice:
            duration = voice.getnframes() / voice.getframerate()
        first()
        self.caption(caption)
        end = self.stills(directory, 0, min(duration / 2, 4) if second else duration + .5)
        if second:
            second()
            self.caption(caption)
            self.stills(directory, end, duration + .5 - end / FPS)
        video = directory / "clip.mp4"
        encode("-framerate", FPS, "-i", directory / "%04d.jpg", "-i", audio,
               "-t", f"{duration + .35:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "24", "-pix_fmt", "yuv420p",
               "-af", "apad", "-c:a", "aac", "-b:a", "96k", video)
        self.clips.append(video)

    def caption(self, content):
        self.page.evaluate("""caption => {
            document.getElementById('course-recording-caption')?.remove();
            const label = document.createElement('div');
            label.id = 'course-recording-caption';
            label.setAttribute('style', 'position:fixed;z-index:2147483647;left:18px;bottom:18px;padding:8px 12px;background:#122219;color:#dbf8a1;border:1px solid #819d66;font:16px Segoe UI,Microsoft YaHei,sans-serif;pointer-events:none');
            label.textContent = caption;
            document.body.appendChild(label);
        }""" , content)

    def finish(self):
        listing = WORK / "clips.txt"
        listing.write_text("\n".join("file '" + clip.relative_to(WORK).as_posix() + "'" for clip in self.clips), encoding="utf-8")
        encode("-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", "-movflags", "+faststart", ROOT / "runtime/demo.mp4")


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(EDGE) if EDGE.exists() else None)
        page = browser.new_page(viewport={"width": 1280, "height": 736}, reduced_motion="reduce")
        demo = Recorder(page)
        demo.clip("团队站点 · 天文观测档案", "这是互联网数据库开发课程的团队网站。首页汇集团队成员、天体目录、观测笔记、访客留言与作业下载。",
                  lambda: page.goto(SITE))

        def atlas():
            page.get_by_role("link", name="探索观测数据").click()
            expect(page.locator("#chart .bar")).to_have_count(12)

        def stars():
            page.get_by_role("button", name="星云", exact=True).click()
            expect(page.locator("#count-sessions")).to_have_text("4")
            page.locator("#chart .bar").last.click()

        demo.clip("动态数据 · 分类筛选", "在观测台，默认显示十二场记录。切换到星云后，页面向数据库重新读取分类数据。点击柱条，可以查看单日时长。",
                  atlas, stars)

        page.goto(SITE + "/admin")
        page.get_by_label("用户名").fill("observer")
        page.get_by_label("密码").fill(os.environ["OBS_ADMIN_PASSWORD"])
        page.get_by_role("button", name="登录").click()
        expect(page.get_by_role("heading", name="团队资料")).to_be_visible()
        demo.clip("管理后台 · 资料维护与发布", "登录后台后，可以维护团队与成员资料。我们也可以把观测笔记保持为草稿，确认内容后，再选择公开。",
                  lambda: None, lambda: page.get_by_role("link", name="信息发布").click())
        demo.clip("管理后台 · 留言审核", "访客的新留言首先进入待审核状态。通过审核后，公开页面会读取这条留言。后台保留管理操作记录。",
                  lambda: page.get_by_role("link", name="留言审核").click())

        def lab():
            page.goto(SITE + "/lab")
            page.get_by_role("button", name="切换识别状态").click()
            page.get_by_role("button", name="发送 GET").click()
            expect(page.locator("#lab-output")).to_contain_text("GET · HTTP 200")

        def lab_post():
            page.get_by_role("button", name="发送 POST").click()
            expect(page.locator("#lab-output")).to_contain_text("POST · HTTP 200")

        demo.clip("个人作业 · 前端实验", "前端实验用捷奎瑞切换识别状态。这里先发出查询请求，读取星云数据，然后用提交请求发送目标编号和接收预览结果。",
                  lab, lab_post)
        demo.clip("个人作业 · WordPress", "这是单独安装的 WordPress 观测日志，启用了数据库模块和自定义主题。首页展示三篇观测文章。",
                  lambda: page.goto(WORDPRESS))
        demo.clip("课程交付 · 作业下载", "从网站顶部打开作业下载。这里列出三份个人作业、团队文档、答辩演示和本段录屏。",
                  lambda: page.goto(SITE + "/downloads"))
        demo.finish()
        browser.close()


if __name__ == "__main__":
    main()
