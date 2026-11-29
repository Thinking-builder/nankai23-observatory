/* 欧阳子恒：在真实JSONPlaceholder网页折叠代码，不改变原站服务器。 */
(() => {
    const $=globalThis.jQuery;
    if(!$ || location.origin!=='https://jsonplaceholder.typicode.com' || $('#cw-oy-experiment').length) return;
    const $guide=$('#guide');
    if(!$guide.length) throw Error('当前网页缺少Guide区域。');
    const $panel=$('<section id="cw-oy-experiment"><strong>jQuery 实验：代码示例折叠</strong><p>由本地Chrome扩展注入，非网站原生功能。</p><button id="cw-code-toggle" type="button" aria-expanded="true">折叠当前代码示例</button><span id="cw-code-state" role="status"> 示例已展开</span></section>');
    $panel.css({border:'2px solid #2a5987',padding:'16px',margin:'16px 0',background:'#edf5ff',color:'#183653'});
    $panel.find('button').css({border:'1px solid #2a5987',borderRadius:'3px',padding:'6px 12px',background:'#fff',cursor:'pointer',marginTop:'8px'});
    $panel.find('#cw-code-state').css({display:'inline-block',marginLeft:'12px'});
    $guide.find('h2').first().after($panel);
    let $blocks=$();
    $('#cw-code-toggle').on('click', function () {
        const expanded=$(this).attr('aria-expanded')!=='true';
        if(!expanded) $blocks=$guide.find('pre:visible');
        $blocks.toggle(expanded);
        $(this).attr('aria-expanded', String(expanded));
        $(this).text(expanded ? '折叠当前代码示例' : '展开当前代码示例');
        $('#cw-code-state').text(expanded ? ' 示例已展开' : ' 示例已折叠');
    });
})();
