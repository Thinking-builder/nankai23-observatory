"""Capture course evidence and exercise the public/admin browser flows."""
import argparse
import json
import os
from pathlib import Path
import sqlite3

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "coursework" / "evidence"
SITE = os.environ.get("OBS_SITE_URL", "http://127.0.0.1:8080")
WORDPRESS = "http://127.0.0.1:8081"
EDGE = Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe"


def save(page, name, **options):
    page.evaluate("document.fonts.ready")
    page.screenshot(path=EVIDENCE / (name + ".png"), animations="disabled", **options)


def request_log(response, name):
    request = response.request
    safe_headers = lambda entries: [
        (item["name"], item["value"])
        for item in entries
        if item["name"].lower() not in {"cookie", "set-cookie", "authorization", "x-csrf-token"}
    ]
    request_headers = "\n".join(f"{key}: {value}" for key, value in safe_headers(request.headers_array()))
    response_headers = "\n".join(f"{key}: {value}" for key, value in safe_headers(response.headers_array()))
    data = json.dumps(response.json(), ensure_ascii=False, indent=2)
    payload = request.post_data or ""
    initial = f"{request.method} {request.url}\n{request_headers}\n\n{payload}"
    final = f"HTTP {response.status} {response.status_text}\n{response_headers}\n\n{data}\n"
    (EVIDENCE / (name + ".txt")).write_text(initial + "\n\n" + final, encoding="utf-8", newline="\n")


def exercise(page, mobile):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(SITE)
    expect(page.locator("h1")).to_have_text("天文观测档案")
    expect(page.locator("#chart .bar")).to_have_count(12)
    save(page, "site-home")
    page.get_by_role("link", name="探索观测数据").click()
    page.wait_for_timeout(750)
    save(page, "site-atlas")
    page.get_by_role("button", name="星云", exact=True).click()
    expect(page.locator("#count-targets")).to_have_text("2")
    expect(page.locator("#count-sessions")).to_have_text("4")
    page.locator("#chart .bar").last.click()
    expect(page.locator("#chart-status")).to_contain_text("分钟")
    save(page, "site-filter")
    page.get_by_role("link", name="猎户座重新升起").click()
    expect(page.locator("h1")).to_have_text("猎户座重新升起")
    assert page.request.get(SITE + "/notes/9999999").status == 404

    mobile.goto(SITE)
    expect(mobile.locator("h1")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth === innerWidth")
    save(mobile, "site-mobile")

    page.goto(SITE + "/lab")
    expect(page.locator("#lab-state")).to_have_text("待识别")
    save(page, "lab-before")
    page.get_by_role("button", name="切换识别状态").click()
    expect(page.locator("#lab-state")).to_contain_text("已识别")
    save(page, "lab-after")
    for method in ("GET", "POST"):
        with page.expect_response(lambda response: "/lab/api" in response.url and response.request.method == method) as event:
            page.get_by_role("button", name=f"发送 {method}").click()
        expect(page.locator("#lab-output")).to_contain_text(f"{method} · HTTP 200")
        request_log(event.value, "lab-" + method.lower())
        save(page, "lab-" + method.lower())
    assert page.request.post(SITE + "/lab/api", data={"target": "invalid"}, headers={
        "X-CSRF-Token": page.locator('meta[name=csrf-token]').get_attribute("content"),
    }).status == 400
    assert page.request.post(SITE + "/message", form={"name": "check", "body": "check"}).status == 400

    page.goto(SITE + "/#contact")
    page.get_by_label("昵称").fill("演示访客")
    page.get_by_label("留言", exact=True).fill("演示流程：这条留言会经过后台审核。")
    page.get_by_role("button", name="提交留言").click()
    expect(page.get_by_text("留言已提交，审核通过后会公开显示。")).to_be_visible()
    assert page.get_by_text("演示流程：这条留言会经过后台审核。", exact=True).count() == 0
    save(page, "site-message")

    page.goto(SITE + "/admin")
    page.get_by_label("用户名").fill("observer")
    page.get_by_label("密码").fill(os.environ["OBS_ADMIN_PASSWORD"])
    page.get_by_role("button", name="登录").click()
    expect(page.get_by_role("heading", name="团队资料")).to_be_visible()
    save(page, "admin-profile")
    page.get_by_label("副标题").fill("把观测数据带回地球")
    page.get_by_role("button", name="保存资料").click()
    expect(page.get_by_text("已保存。", exact=True)).to_be_visible()
    public = page.context.new_page()
    public.goto(SITE)
    expect(public.get_by_text("把观测数据带回地球", exact=True)).to_be_visible()

    page.get_by_role("link", name="个人介绍").click()
    page.get_by_role("link", name="王雨萌").click()
    page.get_by_label("简介").fill("演示更新：负责观测时段和原始记录。")
    page.get_by_role("button", name="保存成员").click()
    expect(page.get_by_text("已保存。", exact=True)).to_be_visible()
    public.reload()
    expect(public.get_by_text("演示更新：负责观测时段和原始记录。")).to_be_visible()

    page.get_by_role("link", name="信息发布").click()
    page.get_by_label("标题").fill("演示观测笔记")
    page.get_by_label("摘要").fill("从后台发布的观测测试记录。")
    page.get_by_label("正文").fill("校验公开页面是否出现这篇现场笔记。")
    page.get_by_label("发布状态").select_option("draft")
    page.get_by_role("button", name="保存笔记").click()
    expect(page.get_by_text("已保存。", exact=True)).to_be_visible()
    public.reload()
    expect(public.get_by_text("演示观测笔记", exact=True)).to_have_count(0)
    page.get_by_role("link", name="演示观测笔记（草稿）").click()
    page.get_by_label("发布状态").select_option("published")
    save(page, "admin-publish")
    page.get_by_role("button", name="保存笔记").click()
    expect(page.get_by_text("已保存。", exact=True)).to_be_visible()
    public.reload()
    expect(public.get_by_role("link", name="演示观测笔记")).to_be_visible()

    page.get_by_role("link", name="留言审核").click()
    item = page.locator("article").filter(has_text="演示访客").first
    expect(item).to_be_visible()
    item.get_by_label("留言状态").select_option("approved")
    item.get_by_role("button", name="更新").click()
    expect(page.get_by_text("已保存。", exact=True)).to_be_visible()
    save(page, "admin-moderation")
    public.goto(SITE + "/#contact")
    public.reload()
    expect(public.get_by_text("演示流程：这条留言会经过后台审核。", exact=True)).to_be_visible()

    page.get_by_role("link", name="观测记录").click()
    page.get_by_label("天体").select_option(label="M42 猎户座大星云")
    page.get_by_label("日期").fill("2026-11-17")
    page.get_by_label("时长（分钟）").fill("35")
    page.get_by_label("记录").fill("E2E 观测记录，用来核对图表从数据库动态读取。")
    page.get_by_role("button", name="保存观测").click()
    expect(page.get_by_text("已保存。", exact=True)).to_be_visible()
    new = page.request.get(SITE + "/api/atlas?category=1").json()
    assert new["stats"]["sessions"] == 5 and new["stats"]["minutes"] == 415
    page.get_by_role("link", name="操作日志").click()
    expect(page.get_by_text("observation #13")).to_be_visible()
    save(page, "admin-audit")
    page.get_by_role("button", name="退出登录").click()
    expect(page.get_by_role("heading", name="管理登录")).to_be_visible()
    assert not errors, errors


def wordpress(page):
    page.goto(WORDPRESS)
    expect(page.get_by_role("heading", name="时角观测日志")).to_be_visible()
    expect(page.locator(".entry")).to_have_count(3)
    save(page, "wordpress-home")
    page.goto(WORDPRESS + "/wp-login.php")
    page.locator("#user_login").fill("journal")
    page.locator("#user_pass").fill(os.environ["WP_DEMO_PASSWORD"])
    page.locator("#wp-submit").click()
    expect(page.locator("#wpbody-content h1")).to_contain_text("Dashboard")
    save(page, "wordpress-admin")
    page.goto(WORDPRESS + "/wp-admin/plugins.php")
    expect(page.get_by_text("SQLite Database Integration", exact=True).first).to_be_visible()
    save(page, "wordpress-plugin")
    page.goto(WORDPRESS + "/wp-admin/themes.php")
    expect(page.get_by_text("Hour Angle Field Journal").first).to_be_visible()
    save(page, "wordpress-theme")


def restore(db_snapshot):
    with sqlite3.connect(db_snapshot) as backup, sqlite3.connect(ROOT / "local/observatory.sqlite") as current:
        backup.backup(current)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--wordpress-only", action="store_true")
    args = parser.parse_args()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    snapshot = ROOT / "runtime/evidence-snapshot.sqlite"
    with sqlite3.connect(ROOT / "local/observatory.sqlite") as db, sqlite3.connect(snapshot) as temp:
        db.backup(temp)
        assert db.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name LIKE 'obs_%'").fetchone()[0] == 13
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=str(EDGE) if EDGE.exists() else None)
        context = browser.new_context(viewport={"width": 1440, "height": 950})
        page = context.new_page()
        try:
            if not args.wordpress_only:
                mobile = browser.new_page(viewport={"width": 390, "height": 795}, is_mobile=True, has_touch=True)
                exercise(page, mobile)
                url = (ROOT / "coursework/personal/欧阳子恒/02/prototype/index.html").as_uri()
                page.goto(url)
                save(page, "prototype")
                page.get_by_text("星云", exact=True).click()
                expect(page.get_by_text("380 分钟")).to_be_visible()
                page.get_by_role("link", name="查看详情").click()
                expect(page.get_by_role("heading", name="猎户座大星云")).to_be_visible()
                save(page, "prototype-detail")
            wordpress(page)
            print("Browser evidence complete.")
        finally:
            browser.close()
            restore(snapshot)


if __name__ == "__main__":
    main()
