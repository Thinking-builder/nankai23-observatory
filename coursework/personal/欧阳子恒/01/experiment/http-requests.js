/* 在JSONPlaceholder真实页面的Chrome DevTools Sources > Snippets运行。 */
(async () => {
    if(location.origin !== 'https://jsonplaceholder.typicode.com') throw Error('请先打开JSONPlaceholder网页');
    const results=[];
    for(const method of ['GET','POST']) {
        const response=await fetch(method==='GET'?'/posts/1':'/posts',{
            method,
            headers:method==='POST'?{'Content-Type':'application/json; charset=UTF-8'}:{},
            body:method==='POST'?JSON.stringify({title:'Course request example',body:'A public API experiment',userId:1}):undefined
        });
        const data=await response.json();
        console.info(method,response.status,data);results.push({method,status:response.status,data});
    }
    return results;
})();
