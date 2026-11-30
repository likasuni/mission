const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [n,w] of [['bm',390],['bd',1000]]){const p=await b.newPage({viewport:{width:w,height:800},deviceScaleFactor:n=='bm'?2:1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('**/*',r=>{const x=r.request().url();x.startsWith('http://localhost')?r.continue():r.abort()});
await p.goto('http://localhost:8765/_blogtest.html',{waitUntil:'load'}).catch(()=>{});await p.waitForTimeout(1500);
await p.screenshot({path:n+'.png',fullPage:true})}await b.close()})()
