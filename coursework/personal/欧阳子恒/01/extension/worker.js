"use strict";
const KEY = "jsonplaceholder-comparison-v2";
const URLS = {GET:"https://jsonplaceholder.typicode.com/posts/1",POST:"https://jsonplaceholder.typicode.com/posts"};
chrome.runtime.onMessage.addListener((message, sender, reply) => {
    if (sender.id !== chrome.runtime.id || !['request','clear'].includes(message?.action)) return false;
    (async() => {
        if(message.action === 'clear') { await chrome.storage.local.remove(KEY); return {ok:true}; }
        const method=message.method;
        if(!Object.hasOwn(URLS,method)) throw Error('不支持的请求方法');
        const headers=method==='POST'?{'Content-Type':'application/json; charset=UTF-8'}:{};
        const body=method==='POST'?JSON.stringify({title:'Course request example',body:'A public API experiment',userId:1}):undefined;
        const response=await fetch(URLS[method],{method,headers,body,credentials:'omit',cache:'no-store',signal:AbortSignal.timeout(15000)});
        const text=await response.text();
        const record={method,url:URLS[method],status:response.status,statusText:response.statusText,at:new Date().toISOString(),contentType:response.headers.get('content-type'),requestBody:body || '',responseBody:text};
        if(!response.ok) throw Error('HTTP '+response.status+'；本次未保存成功结果');
        const existing=(await chrome.storage.local.get(KEY))[KEY] || {};
        existing[method]=record;await chrome.storage.local.set({[KEY]:existing});
        return {ok:true,record};
    })().then(reply).catch(e=>reply({ok:false,error:e.message || '网络请求失败'}));
    return true;
});
