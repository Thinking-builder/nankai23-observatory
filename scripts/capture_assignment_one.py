"""Exercise assignment one on two real external sites using installed Google Chrome.

Only temporary Chrome profiles are used. HARs published with the assignments are
filtered to the experiment's requests and strip cookies, auth and client IPs.
"""
import argparse
import base64
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
OWNERS={'王雨萌':'https://httpbin.org/forms/post','欧阳子恒':'https://jsonplaceholder.typicode.com/'}
SECRET_HEADERS={'cookie','set-cookie','authorization','proxy-authorization','x-csrf-token','x-forwarded-for','x-real-ip'}


def sanitized_body(text):
    try:
        value=json.loads(text)
        if isinstance(value,dict) and 'origin' in value:value['origin']='[REDACTED client IP]'
        if isinstance(value,dict) and isinstance(value.get('headers'),dict):
            value['headers']={k:v for k,v in value['headers'].items() if k.lower() not in SECRET_HEADERS}
        return json.dumps(value,ensure_ascii=False,indent=2)
    except (ValueError,TypeError):return text


def save_response(response,folder,label):
    req=response.request
    headers=lambda values:[v for v in values if v['name'].lower() not in SECRET_HEADERS]
    record={'capturedAt':datetime.now(timezone.utc).isoformat(),'request':{'method':req.method,'url':req.url,'headers':headers(req.headers_array()),'body':req.post_data or ''},'response':{'status':response.status,'statusText':response.status_text,'headers':headers(response.headers_array()),'body':sanitized_body(response.text())},'redaction':'Cookies/authentication headers and echoed client IP removed; HTTP fields otherwise captured from Chrome.'}
    (folder/(label+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    r=record['request'];s=record['response']
    text=r['method']+' '+r['url']+'\n'+'\n'.join(v['name']+': '+v['value'] for v in r['headers'])+'\n\n'+r['body']+'\n\nHTTP '+str(s['status'])+' '+s['statusText']+'\n'+'\n'.join(v['name']+': '+v['value'] for v in s['headers'])+'\n\n'+s['body']+'\n\n[脱敏说明] '+record['redaction']+'\n'
    (folder/(label+'.txt')).write_text(text)
    return record


class ChromeExperiment:
    def __init__(self,context,owner,existing_page=None,existing_tabid=None):
        self.context=context;self.owner=owner;self.base=ROOT/'coursework/personal'/owner/'01';self.folder=self.base/'evidence';self.folder.mkdir(exist_ok=True)
        self.browser=context.browser.new_browser_cdp_session();self.answers={};self.counter=0
        self.browser.on('Target.receivedMessageFromTarget',self.received)
        if existing_page is not None:
            self.page=existing_page;self.tabid=existing_tabid
            self.page.goto(OWNERS[owner],wait_until='domcontentloaded')
        else:
            with context.expect_page(timeout=30000) as created:
                self.tabid=self.browser.send('Target.createTarget',{'url':OWNERS[owner],'forTab':True})['targetId']
            self.page=created.value
            self.page.wait_for_load_state('domcontentloaded',timeout=30000)
        self.extid=self.browser.send('Extensions.loadUnpacked',{'path':str(self.base/'extension')})['id']
        self.page.wait_for_timeout(500)
        self.version=self.browser.send('Browser.getVersion')['product']
        self.popup_id=None
    def received(self,e):
        message=json.loads(e['message'])
        if 'id' in message:self.answers[message['id']]=message
    def call(self,session,method,params=None):
        self.counter+=1;ident=self.counter
        self.browser.send('Target.sendMessageToTarget',{'sessionId':session,'message':json.dumps({'id':ident,'method':method,'params':params or {}})})
        deadline=time.monotonic()+25
        while time.monotonic()<deadline:
            if ident in self.answers:
                result=self.answers.pop(ident)
                if 'error' in result:raise RuntimeError(result['error'])
                return result['result']
            self.page.wait_for_timeout(25)
        raise TimeoutError(method)
    def js(self,expression):
        result=self.call(self.session,'Runtime.evaluate',{'expression':expression,'returnByValue':True,'awaitPromise':True})
        if result.get('exceptionDetails'):raise RuntimeError(result['exceptionDetails'])
        return result['result'].get('value')
    def open_popup(self, valid=True):
        self.close_popup();self.page.bring_to_front()
        self.browser.send('Extensions.triggerAction',{'id':self.extid,'targetId':self.tabid})
        self.page.wait_for_timeout(250)
        targets=self.browser.send('Target.getTargets')['targetInfos']
        info=next(t for t in targets if t['url'].startswith('chrome-extension://'+self.extid+'/popup'))
        self.popup_id=info['targetId'];self.session=self.browser.send('Target.attachToTarget',{'targetId':self.popup_id,'flatten':False})['sessionId']
        self.wait("!document.querySelector('#experiment').disabled" if valid else "document.querySelector('#experiment').disabled && document.querySelector('#status').textContent.includes('请')")
    def close_popup(self):
        if self.popup_id:
            self.browser.send('Target.closeTarget',{'targetId':self.popup_id});self.popup_id=None
    def wait(self,expression):
        deadline=time.monotonic()+22
        while time.monotonic()<deadline:
            if self.js(expression):return
            self.page.wait_for_timeout(75)
        raise AssertionError('Popup condition not met: '+expression+'; '+str(self.js('document.body.innerText')))
    def click(self,selector):
        self.js('document.querySelector('+json.dumps(selector)+').click()')
    def popup_shot(self,name):
        data=self.call(self.session,'Page.captureScreenshot',{'format':'png','captureBeyondViewport':True})['data']
        (self.folder/(name+'.png')).write_bytes(base64.b64decode(data))
        if name in ['extension-saved','extension-restored']:
            detail=self.call(self.session,'Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':{'x':0,'y':0,'width':390,'height':284,'scale':1}})['data']
            (self.folder/(name+'-focus.png')).write_bytes(base64.b64decode(detail))
        if name=='extension-comparison':
            for method in ['get','post']:
                if method=='post':self.js("document.querySelector('#post-output').scrollTop=document.querySelector('#post-output').scrollHeight")
                box=self.js("(() => {const r=document.querySelector('#"+method+"-output').getBoundingClientRect();return {x:0,y:Math.max(0,r.y+scrollY-44),width:390,height:r.height+45,scale:1};})()")
                detail=self.call(self.session,'Page.captureScreenshot',{'format':'png','captureBeyondViewport':True,'clip':box})['data']
                (self.folder/('extension-'+method+'-detail.png')).write_bytes(base64.b64decode(detail))
    def page_shot(self,name,locator=None):
        self.page.evaluate('document.fonts.ready')
        (self.page.locator(locator) if locator else self.page).screenshot(path=self.folder/(name+'.png'),animations='disabled')
    def manager_shot(self):
        manager=self.context.new_page();manager.goto('chrome://extensions/?id='+self.extid)
        expect(manager.get_by_role('heading',name='表单草稿助手' if self.owner=='王雨萌' else '接口响应对照器',exact=True)).to_be_visible()
        manager.screenshot(path=self.folder/'chrome-extension.png',animations='disabled')
        manager.close();self.page.bring_to_front()


def fill_form(p):
    p.locator('[name=custname]').fill('Demo Student')
    p.locator('[name=custtel]').fill('00000000000')
    p.locator('[name=custemail]').fill('demo@example.com')
    p.locator('[name=size][value=small]').check()
    p.locator('[name=topping][value=cheese]').check()
    p.locator('[name=topping][value=onion]').check()
    p.locator('[name=delivery]').fill('18:30')
    p.locator('[name=comments]').fill('Public HTTP form exercise; no real order.')


def wang(e):
    p=e.page;p.goto(OWNERS[e.owner],wait_until='domcontentloaded')
    fill_form(p);e.page_shot('external-page')
    with p.expect_response(lambda r:'/get?' in r.url and r.request.method=='GET') as result:
        p.evaluate((e.base/'experiment/http-requests.js').read_text())
    assert result.value.status==200;save_response(result.value,e.folder,'http-get')
    with p.expect_response(lambda r:urlparse(r.url).path=='/post' and r.request.method=='POST') as result:
        p.get_by_role('button',name='Submit order').click()
    p.wait_for_load_state('domcontentloaded');assert result.value.status==200
    post=save_response(result.value,e.folder,'http-post');assert json.loads(post['response']['body'])['form']['custname']=='Demo Student'
    p.goto(OWNERS[e.owner],wait_until='domcontentloaded');fill_form(p)
    e.open_popup();e.click('#save');e.wait("document.querySelector('#status').textContent.includes('已保存')");e.popup_shot('extension-saved');e.close_popup()
    p.reload(wait_until='domcontentloaded');assert p.locator('[name=custname]').input_value()==''
    submits=[];p.on('request',lambda req:submits.append(req.method) if req.method=='POST' else None)
    e.open_popup();e.click('#restore');e.wait("document.querySelector('#status').textContent.includes('已恢复')");e.popup_shot('extension-restored');e.close_popup()
    assert p.locator('[name=custname]').input_value()=='Demo Student'
    assert p.locator('[name=size][value=small]').is_checked()
    assert p.locator('[name=topping][value=cheese]').is_checked() and p.locator('[name=topping][value=onion]').is_checked()
    assert p.locator('[name=delivery]').input_value()=='18:30' and not submits
    e.page_shot('form-restored')
    e.open_popup();e.click('#experiment');e.wait("document.querySelector('#status').textContent.includes('已启动')");e.close_popup()
    assert p.locator('#cw-wang-experiment').count()==1
    e.page_shot('jquery-before','#cw-wang-experiment')
    p.locator('#cw-summary-toggle').click();expect(p.locator('#cw-summary')).to_contain_text('custname: Demo Student')
    expect(p.locator('#cw-summary-toggle')).to_have_attribute('aria-expanded','true');e.page_shot('jquery-after','#cw-wang-experiment')
    p.locator('#cw-summary-toggle').click();expect(p.locator('#cw-summary')).to_be_hidden()
    e.open_popup();e.click('#experiment');e.wait("document.querySelector('#status').textContent.includes('已启动')");e.close_popup();assert p.locator('#cw-wang-experiment').count()==1
    e.open_popup();e.click('#clear');e.wait("document.querySelector('#status').textContent.includes('已清除')")
    e.click('#restore');e.wait("document.querySelector('#status').textContent.includes('没有可恢复')");e.close_popup()
    assert p.locator('[name=custname]').input_value()=='Demo Student'
    e.manager_shot()
    return ['native form POST 200','GET query echo 200','draft persistence and restoration across reload','radio, multiple checkboxes and time restored','restore sends no POST','clear and empty restore','jQuery toggles and no duplicate injection']


def ouyang(e):
    p=e.page;p.goto(OWNERS[e.owner],wait_until='domcontentloaded')
    p.locator('#guide').scroll_into_view_if_needed();e.page_shot('external-page')
    requests=[]
    def collect(response):
        parsed=urlparse(response.url)
        if parsed.hostname=='jsonplaceholder.typicode.com' and parsed.path in ['/posts','/posts/1'] and response.request.method in ['GET','POST']:
            requests.append(response)
    p.on('response',collect)
    p.evaluate((e.base/'experiment/http-requests.js').read_text())
    for method in ['GET','POST']:
        response=next(r for r in requests if r.request.method==method)
        assert response.status==(200 if method=='GET' else 201)
        save_response(response,e.folder,'http-'+method.lower())
    p.remove_listener('response',collect)
    e.open_popup();e.click('#experiment');e.wait("document.querySelector('#status').textContent.includes('已启动')");e.close_popup()
    p.locator('#cw-oy-experiment').scroll_into_view_if_needed();e.page_shot('jquery-before')
    box=p.locator('#cw-oy-experiment').bounding_box()
    p.screenshot(path=e.folder/'jquery-before-focus.png',clip={**box,'height':300})
    before=p.locator('#guide pre:visible').count();assert before>=1
    p.locator('#cw-code-toggle').click();assert p.locator('#guide pre:visible').count()==0
    expect(p.locator('#cw-code-toggle')).to_have_attribute('aria-expanded','false');e.page_shot('jquery-after')
    box=p.locator('#cw-oy-experiment').bounding_box();p.screenshot(path=e.folder/'jquery-after-focus.png',clip={**box,'height':300})
    p.locator('#cw-code-toggle').click();assert p.locator('#guide pre:visible').count()==before
    e.open_popup();e.click('#experiment');e.wait("document.querySelector('#status').textContent.includes('已启动')");e.close_popup();assert p.locator('#cw-oy-experiment').count()==1
    e.open_popup()
    e.click('#get');e.wait("document.querySelector('#status').textContent.includes('GET 已完成')")
    assert 'HTTP 200' in e.js("document.querySelector('#get-output').textContent")
    e.popup_shot('extension-get')
    e.click('#post');e.wait("document.querySelector('#status').textContent.includes('POST 已完成')")
    assert 'HTTP 201' in e.js("document.querySelector('#post-output').textContent")
    e.popup_shot('extension-comparison');e.close_popup()
    e.open_popup();assert '上次成功记录' in e.js("document.querySelector('#post-output').textContent")
    # Fail real extension requests after persistence is proved; never substitute a success response.
    e.context.set_offline(True)
    e.click('#get');e.wait("document.querySelector('#status').textContent.includes('请求失败')")
    assert e.js("document.querySelector('#get-output').textContent")=='请求失败，未显示旧结果。'
    e.popup_shot('extension-offline');e.context.set_offline(False)
    e.click('#clear');e.wait("document.querySelector('#status').textContent.includes('已清空')");e.close_popup()
    e.open_popup();assert e.js("document.querySelector('#get-output').textContent")=='尚未请求';e.close_popup()
    e.manager_shot()
    return ['real page GET 200 and POST 201','jQuery code visibility before/after and restore','no duplicate injection','extension GET/POST and persistence','offline error hides stale response','clear persisted results']


def clean_har(raw,folder,owner):
    data=json.loads(raw.read_text())
    host='httpbin.org' if owner=='王雨萌' else 'jsonplaceholder.typicode.com'
    paths=['/get','/post'] if owner=='王雨萌' else ['/posts/1','/posts']
    entries=[]
    for entry in data['log']['entries']:
        req=entry['request'];url=urlparse(req['url'])
        if url.hostname!=host or url.path not in paths or req['method'] not in ['GET','POST']:continue
        for side in ['request','response']:
            entry[side]['headers']=[h for h in entry[side]['headers'] if h['name'].lower() not in SECRET_HEADERS]
            entry[side]['cookies']=[]
        content=entry['response'].get('content',{})
        if 'text' in content:
            text=base64.b64decode(content['text']).decode('utf-8') if content.get('encoding')=='base64' else content['text']
            content['text']=sanitized_body(text);content.pop('encoding',None)
        entry.pop('serverIPAddress',None)
        entry['comment']='Actual Chrome capture; cookies, auth and client IP redacted.'
        if entry['response']['status'] < 0:entry['comment']+=' Intentional offline test: no HTTP response; negative status is a recorder marker, not an HTTP status code.'
        entries.append(entry)
    data['log']['entries']=entries
    (folder/'network.har').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')


def run(owner_filter=None):
    work=ROOT/'runtime/assignment-one';work.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        for owner in OWNERS:
            if owner_filter and owner!=owner_filter:continue
            with TemporaryDirectory() as profile:
                har=work/('wang-raw.har' if owner=='王雨萌' else 'ouyang-raw.har')
                ctx=pw.chromium.launch_persistent_context(profile,channel='chrome',headless=True,ignore_default_args=['--disable-extensions'],args=['--enable-unsafe-extension-debugging'],viewport={'width':1100,'height':820},record_har_path=har,record_har_content='embed')
                try:
                    e=ChromeExperiment(ctx,owner)
                    checks=wang(e) if owner=='王雨萌' else ouyang(e)
                    e.page.goto('about:blank');e.open_popup(valid=False)
                    assert e.js("[...document.querySelectorAll('button')].every(b=>b.disabled)")
                    e.close_popup();checks.append('unsupported page disables all actions')
                    summary={'owner':owner,'website':OWNERS[owner],'browser':e.version,'capturedAt':datetime.now(timezone.utc).isoformat(),'checks':checks}
                    (e.folder/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
                    print(owner,e.version,'passed:',', '.join(checks),flush=True)
                finally:ctx.close()
                clean_har(har,ROOT/'coursework/personal'/owner/'01/evidence',owner)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--owner',choices=list(OWNERS))
    run(parser.parse_args().owner)
