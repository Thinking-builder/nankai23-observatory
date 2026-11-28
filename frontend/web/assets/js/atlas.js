'use strict';

const initial = document.querySelector('#atlas-data');
const chart = document.querySelector('#chart');
const statusLine = document.querySelector('#chart-status');
const filters = [...document.querySelectorAll('[data-category]')];
let pending;

function renderAtlas(data) {
    document.querySelector('#count-targets').textContent = data.targets.length;
    document.querySelector('#count-sessions').textContent = data.stats.sessions;
    document.querySelector('#count-minutes').textContent = data.stats.minutes;
    const maximum = Math.max(1, ...data.history.map(item => item.minutes));
    statusLine.textContent = data.history.length ? '' : '该分类暂无观测记录。';

    chart.replaceChildren(...data.history.map(item => {
        const button = document.createElement('button');
        button.className = 'bar';
        button.type = 'button';
        button.setAttribute('aria-pressed', 'false');
        const label = item.date + ' · ' + item.minutes + ' 分钟 / ' + item.sessions + ' 场';
        button.setAttribute('aria-label', label);
        const bar = document.createElement('span');
        bar.style.setProperty('--size', (item.minutes / maximum * 86) + '%');
        const date = document.createElement('small');
        date.textContent = item.date.slice(5);
        button.append(bar, date);
        button.addEventListener('pointerenter', () => { statusLine.textContent = label; });
        button.addEventListener('focus', () => { statusLine.textContent = label; });
        button.addEventListener('click', () => {
            chart.querySelector('[aria-pressed="true"]')?.setAttribute('aria-pressed', 'false');
            button.setAttribute('aria-pressed', 'true');
            statusLine.textContent = label;
        });
        return button;
    }));

    const columns = ['code', 'name', 'category', 'constellation', 'distance_ly', 'sessions'];
    document.querySelector('#targets').replaceChildren(...data.targets.map(target => {
        const row = document.createElement('tr');
        columns.forEach(key => { row.insertCell().textContent = target[key]; });
        return row;
    }));
}

filters.forEach(button => button.addEventListener('click', async () => {
    pending?.abort();
    const request = new AbortController();
    pending = request;
    const category = button.dataset.category;
    statusLine.textContent = '正在读取观测数据…';
    try {
        const response = await fetch('/api/atlas' + (category ? '?category=' + encodeURIComponent(category) : ''), {signal: request.signal});
        if (!response.ok) throw new Error('HTTP ' + response.status);
        const data = await response.json();
        if (request.signal.aborted) return;
        renderAtlas(data);
        filters.forEach(filter => filter.setAttribute('aria-pressed', String(filter === button)));
    } catch (error) {
        if (error.name !== 'AbortError') statusLine.textContent = '读取失败，请重新选择分类。';
    }
}));

renderAtlas(JSON.parse(initial.textContent));
