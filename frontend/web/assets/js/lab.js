'use strict';

$('#lab-switch').on('click', function () {
    const recognized = $('#lab-panel').toggleClass('is-recognized').hasClass('is-recognized');
    $('#lab-state').text(recognized ? '已识别 · 猎户座大星云' : '待识别');
    $(this).attr('aria-pressed', String(recognized));
});

$('[data-method]').on('click', async function () {
    const method = this.dataset.method;
    const options = method === 'POST'
        ? { method, headers: {'Content-Type': 'application/json', 'X-CSRF-Token': document.querySelector('meta[name=csrf-token]').content}, body: JSON.stringify({target: 'M42'}) }
        : { method };
    $('#lab-output').text('请求中…');
    try {
        const response = await fetch('/lab/api' + (method === 'GET' ? '?category=1' : ''), options);
        const body = await response.json();
        $('#lab-output').text(method + ' · HTTP ' + response.status + '\n' + JSON.stringify(body, null, 2));
    } catch {
        $('#lab-output').text('请求失败，请重试。');
    }
});
