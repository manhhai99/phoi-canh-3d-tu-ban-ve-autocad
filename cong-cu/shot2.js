const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const L=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];const W=2400,H=1350;
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});
 p.on('pageerror',e=>console.log('pageerror',e.message));
 await p.goto('http://localhost:'+(process.env.PORT||8765)+'/index.html');
 await p.waitForFunction(()=>window.__kcn&&window.__kcn.ready,null,{timeout:180000});
 await p.evaluate(()=>{document.getElementById('panel').style.display='none';document.querySelector('.compass').style.display='none'});
 await p.waitForTimeout(4000);fs.mkdirSync(out,{recursive:true});
 for(const s of L){await p.evaluate(l=>window.__kcn.setLight(l),s.l||'Ban ngày');
  const d=await p.evaluate(v=>{window.__kcn.setCam(v);return window.__kcn.shot()},s.v);
  fs.writeFileSync(`${out}/${s.n}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(s.n)}
 await b.close();
})();
