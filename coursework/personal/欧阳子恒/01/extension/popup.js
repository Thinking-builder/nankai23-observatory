"use strict";
const KEY="jsonplaceholder-comparison-v2";
const status=document.querySelector('#status');
const buttons=[...document.querySelectorAll('button')];
let tab;
function show(method,record,label) {
    document.querySelector('#'+method.toLowerCase()+'-output').textContent=record ? label+'\n'+record.method+' '+record.url+'\nHTTP '+record.status+' · '+record.at+'\n'+record.contentType+'\n'+record.responseBody : '尚未请求';
}
async function run(method) {
    buttons.forEach(b=>b.disabled=true);show(method,null);status.textContent='正在发出 '+method+' 请求…';
    try {
        const result=await chrome.runtime.sendMessage({action:'request',method});
        if(!result?.ok) throw Error(result?.error || '扩展未收到响应');
        show(method,result.record,'本次真实响应');status.textContent=method+' 已完成 · HTTP '+result.record.status;
    } catch(e) {document.querySelector('#'+method.toLowerCase()+'-output').textContent='请求失败，未显示旧结果。';status.textContent='请求失败：'+e.message;}
    finally {buttons.forEach(b=>b.disabled=false);}
}
async function initialize() {
    [tab]=await chrome.tabs.query({active:true,currentWindow:true});
    if(new URL(tab?.url || 'about:blank').origin!=='https://jsonplaceholder.typicode.com') {status.textContent='请打开JSONPlaceholder网站后使用本扩展。';return;}
    buttons.forEach(b=>b.disabled=false);
    const cached=(await chrome.storage.local.get(KEY))[KEY] || {};
    for(const method of ['GET','POST'])show(method,cached[method],'上次成功记录（非本次请求）');
    status.textContent='已连接JSONPlaceholder；可分别请求并对照结果。';
    document.querySelector('#get').addEventListener('click',()=>run('GET'));
    document.querySelector('#post').addEventListener('click',()=>run('POST'));
    document.querySelector('#clear').addEventListener('click',async()=>{await chrome.runtime.sendMessage({action:'clear'});show('GET',null);show('POST',null);status.textContent='本机请求记录已清空。';});
    document.querySelector('#experiment').addEventListener('click',async()=>{
        try {await chrome.scripting.executeScript({target:{tabId:tab.id},files:['vendor/jquery.min.js','jquery-experiment.js']});status.textContent='jQuery实验已启动，请在网页Guide区域操作。';}
        catch(e) {status.textContent='无法启动页面实验：'+e.message;}
    });
}
initialize().catch(e=>status.textContent='无法初始化：'+e.message);
