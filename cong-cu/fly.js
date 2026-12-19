const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const [W,H,FPS,out,start,end]=[+process.argv[2],+process.argv[3],+process.argv[4],process.argv[5],+(process.argv[6]||0),process.argv[7]];
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});
 p.on('pageerror',e=>console.log('pageerror',e.message));
 await p.goto('http://localhost:'+(process.env.PORT||8765)+'/index.html');
 await p.waitForFunction(()=>window.__kcn&&window.__kcn.ready,null,{timeout:180000});
 await p.evaluate(()=>{document.getElementById('panel').style.display='none';document.querySelector('.compass').style.display='none';const s=document.getElementById('show');if(s)s.style.display='none'});
 await p.waitForTimeout(4000);
 const T=await p.evaluate(()=>window.__kcn.FLY_T);const N=Math.round(T*FPS);const E=end?Math.min(N,+end):N;
 fs.mkdirSync(out,{recursive:true});const t0=Date.now();
 for(let i=start;i<=E;i++){
  const d=await p.evaluate(t=>{const k=window.__kcn;k.setCam(k.flyPose(t));return k.shot()},i/FPS);
  fs.writeFileSync(`${out}/f${String(i).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));
  if(i%50==0)console.log(i,'/',E,((Date.now()-t0)/1000).toFixed(0)+'s');
 }
 await b.close();
})();
