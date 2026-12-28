// ===== Lớp quy hoạch vùng (GHEP.dxf) + Cảng HKQT Gia Bình =====
function qhTex(){
 const r=(a,b)=>a+Math.random()*(b-a);
 return {
  res:canvasTex(512,512,(g,w,h)=>{noise(g,w,h,'#cdbb9c',.08,6000);
   const rc=['#9c4a36','#a85a40','#8e8a84','#b8b4ac','#6d7f94','#c46a4a','#d9d4ca'];
   for(let i=0;i<520;i++){const x=r(0,w),y=r(0,h),a=r(6,16),b=r(5,12);g.fillStyle=rc[i%rc.length];g.fillRect(x,y,a,b);g.fillStyle='rgba(0,0,0,.18)';g.fillRect(x+a,y+2,2,b)}
   g.fillStyle='rgba(70,110,50,.55)';for(let i=0;i<140;i++){g.beginPath();g.arc(r(0,w),r(0,h),r(3,7),0,7);g.fill()}},[1/220,1/220]),
  agr:canvasTex(512,512,(g,w,h)=>{const cs=['#7f9e4e','#93ad5a','#6f8f45','#a7b866','#88a34f','#b5b878','#6b8a48'];
   for(let y=0;y<h;y+=64)for(let x=0;x<w;x+=128){g.fillStyle=cs[Math.floor(Math.random()*cs.length)];g.fillRect(x,y,128,64);g.fillStyle='rgba(255,255,255,.05)';for(let k=0;k<64;k+=6)g.fillRect(x,y+k,128,2)}
   g.fillStyle='rgba(120,100,70,.6)';for(let y=0;y<=h;y+=64)g.fillRect(0,y,w,2);for(let x=0;x<=w;x+=128)g.fillRect(x,0,2,h)},[1/420,1/420]),
  grn:canvasTex(512,512,(g,w,h)=>{noise(g,w,h,'#4f7a39',.1,6000);for(let i=0;i<500;i++){g.fillStyle=`rgba(${30+Math.random()*30|0},${70+Math.random()*40|0},30,.7)`;g.beginPath();g.arc(r(0,w),r(0,h),r(4,10),0,7);g.fill()}},[1/160,1/160]),
  pub:canvasTex(256,256,(g,w,h)=>{noise(g,w,h,'#d9cfc6',.06,2500);for(let i=0;i<18;i++){g.fillStyle=['#e8e4de','#b9c4cc','#c9a08c'][i%3];g.fillRect(r(0,w),r(0,h),r(20,44),r(14,30))}},[1/200,1/200]),
  apt:canvasTex(512,512,(g,w,h)=>{noise(g,w,h,'#7fa85a',.07,8000);for(let x=0;x<w;x+=64){g.fillStyle=`rgba(255,255,230,${x%128?0.06:0})`;g.fillRect(x,0,32,h)}},[1/300,1/300]),
 }}
function rwyTex(L){return canvasTex(4096,64,(g,w,h)=>{const s=w/L;noise(g,w,h,'#3e4246',.07,12000);g.fillStyle='#f4f4f0';
  g.fillRect(0,2,w,2);g.fillRect(0,h-4,w,2);
  for(const e of[0,1]){const x0=e?w-60*s:0;for(let k=0;k<8;k++){const y=6+k*6.4;g.fillRect(e?w-60*s:6*s,y,45*s,3.2)}
   for(let d=150;d<=900;d+=150){const xs=e?w-(d+22)*s:d*s;g.fillRect(xs,h/2-12,22*s,5);g.fillRect(xs,h/2+7,22*s,5)}
   const xa=e?w-(400+60)*s:400*s;g.fillRect(xa,h/2-16,60*s,7);g.fillRect(xa,h/2+9,60*s,7)}
  for(let x=120*s;x<w-120*s;x+=66*s)g.fillRect(x,h/2-1,36*s,2)})}
function addQH(Q){
 const T=qhTex(),grp=groups.qh;
 const mat={lu_res:new THREE.MeshStandardMaterial({map:T.res,roughness:.95}),lu_agr:new THREE.MeshStandardMaterial({map:T.agr,roughness:1}),
  lu_grn:new THREE.MeshStandardMaterial({map:T.grn,roughness:1}),lu_pub:new THREE.MeshStandardMaterial({map:T.pub,roughness:.9}),
  lu_ind:new THREE.MeshStandardMaterial({map:tex.yard,color:'#ddd8e4',roughness:.9}),lu_kt:new THREE.MeshStandardMaterial({map:tex.conc,color:'#c9c9c4',roughness:.9}),
  lu_cem:new THREE.MeshStandardMaterial({map:T.grn,color:'#b8b8a0',roughness:1}),water:M.water,apt:new THREE.MeshStandardMaterial({map:T.apt,roughness:1}),
  qroad:M.road,twy:new THREE.MeshStandardMaterial({map:tex.road,color:'#c9c9c9',roughness:.85}),apron:new THREE.MeshStandardMaterial({map:tex.conc,color:'#d7d7d2',roughness:.8}),park:M.park};
 const H={lu_agr:.10,lu_res:.12,lu_ind:.12,lu_grn:.12,lu_pub:.12,lu_kt:.12,lu_cem:.12,water:.16,apt:.14,qroad:.24,park:.2,apron:.21,twy:.23};
 for(const k in Q.qh){const shapes=Q.qh[k].map(mkShape);for(let i=0;i<shapes.length;i+=400){const ge=new THREE.ShapeGeometry(shapes.slice(i,i+400));ge.rotateX(-Math.PI/2);ge.translate(0,H[k]||.12,0);const m=new THREE.Mesh(ge,mat[k]||M.conc);m.receiveShadow=true;grp.add(m)}}
 // nhà xưởng / nhà ga: instanced box
 const roofs=[M.svc,M.roof,M.roofB,M.roofW,M.roofD],walls=[M.svc,new THREE.MeshStandardMaterial({color:'#e4e6e8',roughness:.6}),new THREE.MeshStandardMaterial({color:'#d5dce3',roughness:.6}),new THREE.MeshStandardMaterial({color:'#ecebe6',roughness:.6}),new THREE.MeshStandardMaterial({color:'#cfd3d6',roughness:.6})];
 const box=new THREE.BoxGeometry(1,1,1);box.translate(0,.5,0);const o=new THREE.Object3D();
 for(let v=0;v<5;v++){const L=Q.fac.filter(f=>f[6]===v);if(!L.length)continue;const wm=walls[v],rm=roofs[v];
  const im=new THREE.InstancedMesh(box,[wm,wm,rm,wm,wm,wm],L.length);
  L.forEach((f,i)=>{o.position.set(f[0],0.3,-f[1]);o.rotation.set(0,f[2]*Math.PI/180,0);o.scale.set(f[3],f[5],f[4]);o.updateMatrix();im.setMatrixAt(i,o.matrix)});
  im.castShadow=im.receiveShadow=true;grp.add(im)}
 // đường băng
 for(const r of Q.apt.rwy){const ge=new THREE.PlaneGeometry(r[3],r[4]);ge.rotateX(-Math.PI/2);const m=new THREE.Mesh(ge,new THREE.MeshStandardMaterial({map:rwyTex(r[3]),roughness:.85}));
  m.position.set(r[0],.27,-r[1]);m.rotation.y=r[2]*Math.PI/180;m.receiveShadow=true;grp.add(m)}
 // đài kiểm soát không lưu
 if(Q.apt.tower){const [x,y]=Q.apt.tower;const t=new THREE.Group();
  const s=new THREE.Mesh(new THREE.CylinderGeometry(5,7,82,16),M.white);s.position.y=41;t.add(s);
  const c=new THREE.Mesh(new THREE.CylinderGeometry(13,10,9,16),M.oW);c.position.y=87;t.add(c);
  const rf=new THREE.Mesh(new THREE.CylinderGeometry(9,14,3,16),M.white);rf.position.y=93;t.add(rf);
  t.position.set(x,0,-y);shadow(t);grp.add(t)}
 // máy bay
 const pw=new THREE.MeshStandardMaterial({color:'#f2f4f6',roughness:.35,metalness:.2}),pt=new THREE.MeshStandardMaterial({color:'#1f4e8c',roughness:.4}),pg=new THREE.MeshStandardMaterial({color:'#9aa3aa',roughness:.4,metalness:.5});
 const plane=()=>{const g=new THREE.Group();
  const f=new THREE.Mesh(new THREE.CylinderGeometry(2.9,2.9,56,14),pw);f.rotation.z=Math.PI/2;f.position.y=5;g.add(f);
  const n=new THREE.Mesh(new THREE.SphereGeometry(2.9,14,10),pw);n.scale.set(2.2,1,1);n.position.set(28,5,0);g.add(n);
  const tl=new THREE.Mesh(new THREE.ConeGeometry(2.9,12,14),pw);tl.rotation.z=Math.PI/2;tl.position.set(-34,5.6,0);g.add(tl);
  const wg=new THREE.Shape([new THREE.Vector2(6,0),new THREE.Vector2(-8,30),new THREE.Vector2(-13,30),new THREE.Vector2(-8,0),new THREE.Vector2(-13,-30),new THREE.Vector2(-8,-30)]);
  const w=new THREE.Mesh(new THREE.ExtrudeGeometry(wg,{depth:.7,bevelEnabled:false}),pw);w.rotation.x=Math.PI/2;w.position.set(0,4.2,0);g.add(w);
  const hs=new THREE.Shape([new THREE.Vector2(-30,0),new THREE.Vector2(-36,10),new THREE.Vector2(-39,10),new THREE.Vector2(-37,0),new THREE.Vector2(-39,-10),new THREE.Vector2(-36,-10)]);
  const h=new THREE.Mesh(new THREE.ExtrudeGeometry(hs,{depth:.4,bevelEnabled:false}),pw);h.rotation.x=Math.PI/2;h.position.set(0,6.6,0);g.add(h);
  const vs=new THREE.Shape([new THREE.Vector2(-28,0),new THREE.Vector2(-38,11),new THREE.Vector2(-41,11),new THREE.Vector2(-39,0)]);
  const v=new THREE.Mesh(new THREE.ExtrudeGeometry(vs,{depth:.5,bevelEnabled:false}),pt);v.position.set(0,7.2,-.25);g.add(v);
  for(const z of[-10,10]){const e=new THREE.Mesh(new THREE.CylinderGeometry(1.5,1.5,6,12),pg);e.rotation.z=Math.PI/2;e.position.set(2,2.6,z);g.add(e)}
  return shadow(g)};
 for(const p of Q.apt.planes){const g=plane();g.position.set(p[0],.3,-p[1]);g.rotation.y=p[2]*Math.PI/180;g.scale.setScalar(p[3]);grp.add(g)}
 if(Q.trees&&Q.trees.length)addTrees(Q.trees,Q.tscale,groups.trees);
}
