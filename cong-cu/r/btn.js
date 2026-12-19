const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1200,height:700}});
p.on('pageerror',e=>console.log('pageerror',e.message));
await p.goto('http://localhost:8765/index.html');await p.waitForFunction(()=>window.__kcn&&window.__kcn.ready,null,{timeout:180000});
await p.click('#flyBtn');await p.waitForTimeout(6000);console.log(await p.textContent('#flyBtn'));
await p.screenshot({path:'r/btn.jpg'});await p.click('#flyBtn');console.log(await p.textContent('#flyBtn'));await b.close()})();
