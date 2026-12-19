const {chromium}=require('playwright');
(async()=>{
 const views=(process.argv[2]||'Toàn cảnh').split('|'); const light=process.argv[3]||'Ban ngày'; const W=+(process.argv[4]||1600),H=+(process.argv[5]||900); const out=process.argv[6]||'out';
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});
 p.on('console',m=>{if(m.type()==='error')console.log('console:',m.text())}); p.on('pageerror',e=>console.log('pageerror',e.message));
 await p.goto('http://localhost:8765/index.html');
 await p.waitForFunction(()=>window.__kcn&&window.__kcn.ready,null,{timeout:180000});
 await p.evaluate(()=>{document.getElementById('panel').style.display='none';document.querySelector('.compass').style.display='none'});
 await p.evaluate(l=>window.__kcn.setLight(l),light);
 let i=0;
 for(const v of views){
  await p.evaluate(v=>window.__kcn.go(v,true),v);
  await p.waitForTimeout(2500);
  const d=await p.evaluate(()=>window.__kcn.shot());
  require('fs').writeFileSync(`${out}_${i++}.jpg`,Buffer.from(d.split(',')[1],'base64'));
 }
 await b.close();
})();
