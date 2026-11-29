"""Capture current report screenshots without modifying the live observatory database."""
import json
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
import subprocess
import sys
from playwright.sync_api import sync_playwright, expect
import capture

ROOT = Path(__file__).resolve().parents[1]
PHP = os.environ.get('PHP_BIN', next((str(p) for p in [ROOT/'runtime/php-conda/bin/php', ROOT/'runtime/php/php.exe'] if p.exists()), 'php'))
EVIDENCE = ROOT / 'coursework/evidence'


def shot(page, folder, name, **options):
    page.evaluate('document.fonts.ready')
    page.screenshot(path=folder / (name + '.png'), animations='disabled', **options)


def wordpress(page, port, source, folder):
    base = f'http://127.0.0.1:{port}'
    page.goto(base)
    expect(page.locator('.entry')).to_have_count(3)
    shot(page, folder, 'wordpress-home')
    # Generate an authenticated local inspection session; do not reset the owner's password.
    php = '''$_SERVER['HTTP_HOST']=$argv[2]; $_SERVER['REQUEST_URI']='/';
require $argv[1].'/wp-load.php';
$u=get_user_by('login','journal'); if(!$u)exit(2);
$expiry=time()+1800;
echo json_encode([
["name"=>AUTH_COOKIE,"value"=>wp_generate_auth_cookie($u->ID,$expiry,'auth')],
["name"=>LOGGED_IN_COOKIE,"value"=>wp_generate_auth_cookie($u->ID,$expiry,'logged_in')]]);'''
    result = subprocess.run([PHP, '-r', php, str(source), f'127.0.0.1:{port}'], capture_output=True, check=True)
    cookies = json.loads(result.stdout)
    page.context.add_cookies([{**c, 'domain': '127.0.0.1', 'path': '/', 'httpOnly': True, 'sameSite': 'Lax'} for c in cookies])
    for route, name in [('index.php', 'wordpress-admin'), ('plugins.php', 'wordpress-plugin'), ('themes.php', 'wordpress-theme')]:
        page.goto(base + '/wp-admin/' + route, wait_until='domcontentloaded', timeout=60000)
        expect(page.locator('#wpbody-content')).to_be_visible()
        if name == 'wordpress-plugin':
            expect(page.locator('tr[data-slug=sqlite-database-integration].active').first).to_be_visible()
        if name == 'wordpress-theme':
            expect(page.locator('.theme.active')).to_be_visible()
        shot(page, folder, name)
        if name == 'wordpress-plugin':
            page.locator('tr[data-slug=sqlite-database-integration].active .plugin-title').first.screenshot(path=folder / 'wordpress-plugin-focus.png')
        if name == 'wordpress-theme':
            page.locator('.theme.active').click()
            expect(page.locator('.theme-overlay .theme-info')).to_be_visible()
            label=page.locator('.theme-overlay .current-label').bounding_box()
            title=page.locator('.theme-overlay .theme-name').bounding_box()
            page.screenshot(path=folder / 'wordpress-theme-focus.png', animations='disabled', clip={'x':min(label['x'],title['x']), 'y':label['y'], 'width':max(label['width'],title['width']), 'height':title['y']+title['height']-label['y']+6})


def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    work = ROOT / 'runtime/report-evidence'
    work.mkdir(parents=True, exist_ok=True)
    database = work / 'observatory.sqlite'
    with sqlite3.connect(ROOT / 'local/observatory.sqlite') as live, sqlite3.connect(database) as copy:
        live.backup(copy)
    env = os.environ.copy()
    env.update(OBS_DATABASE=str(database), OBS_ADMIN_PASSWORD=secrets.token_hex(24), OBS_FRONTEND_URL='http://127.0.0.1:8090/', OBS_BACKEND_URL='http://127.0.0.1:8093/admin')
    subprocess.run([PHP, 'yii', 'admin/create', 'observer'], cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
    os.environ['OBS_ADMIN_PASSWORD'] = env['OBS_ADMIN_PASSWORD']
    servers = []
    capture.SITE = 'http://127.0.0.1:8090'
    capture.EVIDENCE = EVIDENCE
    with (work / 'server.log').open('ab') as log:
        try:
            for port, app in [(8090, 'frontend'), (8093, 'backend')]:
                servers.append(subprocess.Popen([PHP, '-S', f'127.0.0.1:{port}', '-t', f'{app}/web', f'{app}/web/router.php'], cwd=ROOT, env=env, stdout=log, stderr=log))
            with sync_playwright() as pw:
                b = pw.chromium.launch()
                p = b.new_context(viewport={'width': 1280, 'height': 780}, reduced_motion='reduce').new_page()
                mobile = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True)
                capture.exercise(p, mobile)
                # All published overview screenshots come from the unchanged live application.
                p.goto('http://127.0.0.1:8080/')
                shot(p, EVIDENCE, 'site-home')
                for anchor, name in [('team', 'site-team'), ('atlas', 'site-atlas')]:
                    p.locator('#' + anchor).scroll_into_view_if_needed()
                    shot(p, EVIDENCE, name)
                p.get_by_role('button', name='星云', exact=True).click()
                expect(p.locator('#count-sessions')).to_have_text('4')
                p.locator('.bar').last.click()
                shot(p, EVIDENCE, 'site-filter')
                p.goto('http://127.0.0.1:8080/downloads')
                shot(p, EVIDENCE, 'site-downloads')
                for owner, variant in [('欧阳子恒', ''), ('王雨萌', '?variant=queue')]:
                    folder = ROOT / 'coursework/personal' / owner / 'evidence'
                    folder.mkdir(parents=True, exist_ok=True)
                    p.set_viewport_size({'width':600,'height':1000})
                    p.goto('http://127.0.0.1:8080/lab' + variant)
                    def labshot(name):
                        shot(p, folder, name)
                        box=p.locator('.lab-panel').bounding_box()
                        p.screenshot(path=folder/(name+'-focus.png'), clip={**box,'height':min(box['height'],360)})
                    labshot('lab-before')
                    button = '切换识别状态' if not variant else '加入观测清单'
                    p.get_by_role('button', name=button).click()
                    labshot('lab-after')
                    for method in ['GET', 'POST']:
                        label = '发送 ' + method if not variant else ('GET 星系列表' if method == 'GET' else 'POST 预览 M31')
                        with p.expect_response(lambda r: '/lab/api' in r.url and r.request.method == method) as event:
                            p.get_by_role('button', name=label).click()
                        assert event.value.status == 200
                        capture.EVIDENCE = folder
                        capture.request_log(event.value, 'lab-' + method.lower())
                        labshot('lab-' + method.lower())
                    p.set_viewport_size({'width':1280,'height':780})
                    source = ROOT / 'coursework/personal' / owner / '02/prototype'
                    p.goto((source / 'index.html').as_uri())
                    shot(p, folder, 'prototype')
                    if owner == '王雨萌':
                        p.get_by_label('昵称').fill('巡夜访客')
                        p.get_by_label('留言内容').fill('想查阅本周的观测时间。')
                        p.get_by_role('button', name='预览回执').click()
                        shot(p, folder, 'prototype-receipt')
                    else:
                        p.get_by_text('星云', exact=True).click()
                        p.get_by_role('link', name='查看详情').click()
                        shot(p, folder, 'prototype-detail')
                    wp_source = ROOT / 'runtime' / ('wordpress-night-checklist' if owner == '王雨萌' else 'wordpress')
                    wordpress(p, 8082 if owner == '王雨萌' else 8081, wp_source, folder)
                # Refresh the compatibility evidence too; no archived UI remains in report inputs.
                ouyang = ROOT / 'coursework/personal/欧阳子恒/evidence'
                for f in EVIDENCE.glob('*.png'):
                    if f.name.startswith(('site-', 'admin-')):shutil.copy2(f, ouyang / f.name)
                for name in ['wordpress-home','wordpress-admin','wordpress-plugin','wordpress-theme','prototype','prototype-detail']:
                    shutil.copy2(ouyang / (name+'.png'), EVIDENCE / (name+'.png'))
                b.close()
        finally:
            for server in servers:server.terminate()
            for server in servers:server.wait(timeout=5)
    print('Fresh team, two labs, two prototypes, and two authenticated WordPress sites captured.')


if __name__ == '__main__':
    main()
