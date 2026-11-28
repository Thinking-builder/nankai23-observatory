'use strict';

const button = document.querySelector('#toggle');
const status = document.querySelector('#status');
const css = 'html { filter: brightness(.79) sepia(.24) !important; }';

function showState(host, enabled) {
    button.textContent = enabled ? '关闭阅读灯' : '打开阅读灯';
    button.setAttribute('aria-pressed', String(enabled));
    status.textContent = host + ' · ' + (enabled ? '已开启' : '已关闭');
}

async function initialize() {
    const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
    if (tab?.id == null || !/^https?:\/\//.test(tab.url ?? '')) {
        status.textContent = '请切换到 HTTP 或 HTTPS 网页。';
        return;
    }
    const url = new URL(tab.url);
    const key = 'reading-lamp:' + url.origin;
    const target = {tabId: tab.id};
    const apply = async (enabled) => {
        if (enabled) {
            await chrome.scripting.removeCSS({target, css});
            await chrome.scripting.insertCSS({target, css});
        } else {
            await chrome.scripting.removeCSS({target, css});
        }
    };
    let enabled = Boolean((await chrome.storage.local.get(key))[key]);
    if (enabled) await apply(true);
    showState(url.host, enabled);
    button.disabled = false;
    button.addEventListener('click', async () => {
        button.disabled = true;
        try {
            await apply(!enabled);
            await chrome.storage.local.set({[key]: !enabled});
            enabled = !enabled;
            showState(url.host, enabled);
        } catch {
            status.textContent = '当前页面禁止修改，请换一个网页。';
        } finally {
            button.disabled = false;
        }
    });
}

initialize().catch(() => { status.textContent = '当前页面禁止修改，请换一个网页。'; });
