"use strict";
const key = "httpbin-form-draft-v2";
const status = document.querySelector("#status");
const preview = document.querySelector("#preview");
const buttons = [...document.querySelectorAll("button")];
let tab;
function formOperation(operation, data) {
    if (location.origin !== "https://httpbin.org" || location.pathname !== "/forms/post") throw Error("请打开指定的httpbin表单。");
    const form = document.querySelector('form[action="/post"]');
    if (!form) throw Error("网页表单结构发生变化。");
    const allowed = ["custname", "custtel", "custemail", "size", "topping", "delivery", "comments"];
    const fields = [...form.elements].filter(e => allowed.includes(e.name) && ["INPUT", "TEXTAREA"].includes(e.tagName));
    if (operation === "read") return fields.map(e => ({name:e.name,type:e.type,value:e.value,checked:e.checked ?? false}));
    for (const element of fields) {
        const field = data.find(f => f.name === element.name && f.type === element.type && (!['radio','checkbox'].includes(f.type) || f.value === element.value));
        if (!field) continue;
        if (["radio", "checkbox"].includes(element.type)) element.checked = field.checked;
        else element.value = field.value;
        element.dispatchEvent(new Event("input", {bubbles:true}));
        element.dispatchEvent(new Event("change", {bubbles:true}));
    }
    return fields.length;
}
async function execute(operation, data = null) {
    const result = await chrome.scripting.executeScript({target:{tabId:tab.id},func:formOperation,args:[operation,data]});
    return result[0].result;
}
async function showDraft() {
    const draft = (await chrome.storage.local.get(key))[key];
    preview.textContent = draft ? JSON.stringify({savedAt:draft.savedAt,fields:draft.fields.filter(f => !['radio','checkbox'].includes(f.type) || f.checked)},null,2) : "尚未保存草稿";
    return draft;
}
async function action(work) {
    buttons.forEach(b => b.disabled=true);
    try { await work(); } catch(e) { status.textContent="操作失败："+e.message; }
    finally { buttons.forEach(b => b.disabled=false); }
}
async function initialize() {
    [tab] = await chrome.tabs.query({active:true,currentWindow:true});
    const url = new URL(tab?.url || "about:blank");
    if (url.origin !== "https://httpbin.org" || url.pathname !== "/forms/post") { status.textContent="请先打开 https://httpbin.org/forms/post，再点击扩展图标。"; return; }
    buttons.forEach(b => b.disabled=false);
    await showDraft();status.textContent="已连接 httpbin 表单；可保存或恢复草稿。";
    document.querySelector("#save").addEventListener("click",() => action(async() => {
        const fields=await execute("read");
        await chrome.storage.local.set({[key]:{savedAt:new Date().toISOString(),fields}});
        await showDraft();status.textContent="草稿已保存到本机。";
    }));
    document.querySelector("#restore").addEventListener("click",() => action(async() => {
        const draft=await showDraft();if(!draft)throw Error("没有可恢复的草稿。");
        await execute("restore",draft.fields);status.textContent="草稿已恢复，尚未提交表单。";
    }));
    document.querySelector("#clear").addEventListener("click",() => action(async() => {
        await chrome.storage.local.remove(key);await showDraft();status.textContent="本机草稿已清除；网页字段保持不变。";
    }));
    document.querySelector("#experiment").addEventListener("click",() => action(async() => {
        await chrome.scripting.executeScript({target:{tabId:tab.id},files:["vendor/jquery.min.js","jquery-experiment.js"]});
        status.textContent="jQuery实验已启动，请在网页点击摘要按钮。";
    }));
}
initialize().catch(e => status.textContent="无法初始化："+e.message);
