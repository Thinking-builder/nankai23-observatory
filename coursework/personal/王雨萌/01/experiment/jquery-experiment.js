/* 王雨萌：在真实httpbin网页进行jQuery摘要实验；不改变服务器内容。 */
(() => {
    const $ = globalThis.jQuery;
    if (!$ || location.origin !== "https://httpbin.org" || location.pathname !== "/forms/post" || $("#cw-wang-experiment").length) return;
    const $panel = $('<section id="cw-wang-experiment"><h2>jQuery 实验：表单摘要</h2><button type="button" id="cw-summary-toggle" aria-expanded="false">显示填写摘要</button><pre id="cw-summary" hidden></pre><p>本实验由本地Chrome扩展注入，并非原网站自带功能。</p></section>');
    $panel.css({border:"2px solid #835c38",background:"#fff8ed",padding:"16px",margin:"16px 0",maxWidth:"650px"});
    $("form").before($panel);
    $('#cw-summary-toggle').on('click', function () {
        const expanded = $(this).attr('aria-expanded') !== 'true';
        const summary = $('form').serializeArray().map(field => field.name + ': ' + field.value).join('\n');
        $('#cw-summary').text(summary || '尚未填写表单');
        $('#cw-summary').prop('hidden', !expanded);
        $(this).attr('aria-expanded', String(expanded));
        $(this).text(expanded ? '收起填写摘要' : '显示填写摘要');
    });
})();
