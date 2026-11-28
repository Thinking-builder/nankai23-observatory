'use strict';

const save = document.querySelector('#save');
const clear = document.querySelector('#clear');
const select = document.querySelector('#select');
const notes = document.querySelector('#notes');
const status = document.querySelector('#status');
const key = 'clippings';

function markdown(entry) {
    const title = entry.title.replace(/[\\\[\]]/g, '\\$&').replace(/\s+/g, ' ');
    const url = entry.url.replace(/[<>]/g, char => encodeURIComponent(char));
    return '- [' + title + '](<' + url + '>)';
}

async function entries() {
    return (await chrome.storage.local.get({[key]: []}))[key];
}

function render(items) {
    notes.value = items.map(markdown).join('\n');
    clear.disabled = select.disabled = items.length === 0;
}

async function initialize() {
    const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
    const url = tab?.url;
    const available = /^https?:\/\//i.test(url ?? '');
    save.disabled = !available;
    status.textContent = available ? '收藏此页的标题和链接。' : '请打开普通 HTTP 或 HTTPS 网页。';
    render(await entries());

    save.addEventListener('click', async () => {
        save.disabled = clear.disabled = true;
        try {
            const items = await entries();
            const next = [{title: tab.title || url, url}, ...items.filter(item => item.url !== url)].slice(0, 20);
            await chrome.storage.local.set({[key]: next});
            status.textContent = '已收藏 · ' + next.length + ' 条';
            render(next);
        } catch {
            status.textContent = '保存失败，请重试。';
            render(await entries());
        } finally {
            save.disabled = false;
        }
    });
    select.addEventListener('click', () => {
        notes.focus();
        notes.select();
        status.textContent = '已选中，可以复制。';
    });
    clear.addEventListener('click', async () => {
        save.disabled = clear.disabled = true;
        try {
            await chrome.storage.local.remove(key);
            render([]);
            status.textContent = '摘录已清空。';
        } catch {
            status.textContent = '清空失败，请重试。';
            clear.disabled = false;
        } finally {
            save.disabled = !available;
        }
    });
}

initialize().catch(() => { status.textContent = '无法读取本地摘录。'; });
