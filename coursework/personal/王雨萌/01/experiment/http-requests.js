/* 在httpbin真实页面的Chrome DevTools Sources > Snippets运行。POST由原生表单提交。 */
(async () => {
    if(location.origin !== 'https://httpbin.org') throw Error('请先打开httpbin网页');
    const response=await fetch('/get?exercise=form-draft');
    const data=await response.json();
    console.info('GET',response.status,data);
    return data;
})();
