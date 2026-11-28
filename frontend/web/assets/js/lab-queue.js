'use strict';

$('#queue-switch').on('click', function () {
    const selected = $(this).attr('aria-pressed') !== 'true';
    $(this).attr('aria-pressed', String(selected)).text(selected ? '移出观测清单' : '加入观测清单');
    $('#queue-panel').toggleClass('is-recognized', selected);
    $('#queue-state').text(selected ? '待观测目标 1 个 · M31' : '待观测目标 0 个');
});

$('[data-method]').on('click', async function () {
    const method = this.dataset.method;
    const output = $('#lab-output').text('请求中…');
    $(this).prop('disabled', true);
    try {
        const request = method === 'GET'
            ? $.ajax({url: '/lab/api', data: {category: 3}, dataType: 'json'})
            : $.ajax({url: '/lab/api', method: 'POST', contentType: 'application/json', headers: {'X-CSRF-Token': document.querySelector('meta[name=csrf-token]').content},
                data: JSON.stringify({target: 'M31'}), dataType: 'json'});
        const response = await request;
        output.text(method + ' · HTTP ' + request.status + '\n' + JSON.stringify(response, null, 2));
    } catch (error) {
        output.text(method + ' · ' + (error.status ? 'HTTP ' + error.status : '请求失败'));
    } finally {
        $(this).prop('disabled', false);
    }
});
