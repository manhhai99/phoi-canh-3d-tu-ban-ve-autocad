# Thêm dựng đồi (núi Rùa) vào viewer: hàm addHill, lời gọi trong build, bật/tắt cây đồi, góc nhìn Núi Rùa
import sys
p=sys.argv[1];s=open(p).read()
HILL=r'''const hillTrees=[];
function addHill(Hl,grp){
 // đồi: chiều cao theo khoảng cách tới chân đồi, làm mượt trên lưới 4 m
 const r=Hl.r,n=r.length/2,C=4;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
 for(let i=0;i<n;i++){x0=Math.min(x0,r[i*2]);x1=Math.max(x1,r[i*2]);y0=Math.min(y0,r[i*2+1]);y1=Math.max(y1,r[i*2+1])}
 x0-=C*2;y0-=C*2;const nx=Math.ceil((x1-x0)/C)+3,ny=Math.ceil((y1-y0)/C)+3;
 const sd=(x,y)=>{let d=1e9,ins=false;for(let i=0,j=n-1;i<n;j=i++){const ax=r[j*2],ay=r[j*2+1],bx=r[i*2],by=r[i*2+1],ex=bx-ax,ey=by-ay;
  const t=Math.max(0,Math.min(1,((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey||1)));d=Math.min(d,Math.hypot(x-ax-ex*t,y-ay-ey*t));
  if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)ins=!ins}return ins?d:-d};
 let F=new Float32Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)F[j*nx+i]=sd(x0+i*C,y0+j*C);
 const raw=F.slice();
 for(let k=0;k<10;k++){const Q=F.slice();for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const q=j*nx+i;Q[q]=(F[q]*4+F[q-1]+F[q+1]+F[q-nx]+F[q+nx])/8}F=Q}
 let mx=0;for(const v of F)mx=Math.max(mx,v);
 const Z=new Float32Array(nx*ny);
 for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const q=j*nx+i,t=Math.max(0,Math.min(1,F[q]/mx)),x=x0+i*C,y=y0+j*C;
  Z[q]=raw[q]<=0?0.2:0.6+Hl.h*Math.pow(Math.sin(t*Math.PI/2),1.15)*(1+.05*Math.sin(x*.045+1)*Math.cos(y*.05))}
 const pos=[],uv=[],ix=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=x0+i*C,y=y0+j*C;pos.push(x,Z[j*nx+i],-y);uv.push(x,y)}
 for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const a=j*nx+i,b=a+1,c=a+nx,d=c+1;if(Math.max(raw[a],raw[b],raw[c],raw[d])>0)ix.push(a,b,d,a,d,c)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();
 const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({map:tex.belt,color:'#b9b08e',roughness:1}));m.castShadow=m.receiveShadow=true;grp.add(m);
 const T=[],S=[],H=[];let sr=7;const rnd=()=>(sr=(sr*16807)%2147483647)/2147483647;
 for(let y=y0;y<y1;y+=4.8)for(let x=x0;x<x1;x+=4.8){const px=x+(rnd()-.5)*4,py=y+(rnd()-.5)*4,s=.8+rnd()*.55;if(sd(px,py)<3)continue;
  const u=(px-x0)/C,v=(py-y0)/C,i=Math.floor(u),j=Math.floor(v),fu=u-i,fv=v-j,q=j*nx+i;
  T.push(px,py);S.push(s);H.push((Z[q]*(1-fu)+Z[q+1]*fu)*(1-fv)+(Z[q+nx]*(1-fu)+Z[q+nx+1]*fu)*fv-.8)}
 const tg=new THREE.Group();addTrees(T,S,tg,H);grp.add(tg);hillTrees.push(tg)}
'''
if 'function addHill' not in s:
    s=s.replace('function addTrees(',HILL+'function addTrees(',1)
# addTrees phải nhận độ cao gốc cây H
import re
m=re.search(r'function addTrees\(T,S,grp\)\{',s)
if m:
    s=s.replace('function addTrees(T,S,grp){','function addTrees(T,S,grp,H){',1)
    s=s.replace('o.position.set(x,0.6,-y);o.rotation.set(0,Math.random()*6.28,0);o.scale.set(1,2.6*s,1)','o.position.set(x,b,-y);o.rotation.set(0,Math.random()*6.28,0);o.scale.set(1,2.6*s,1)',1)
    s=s.replace('const x=T[i*2],y=T[i*2+1],s=S[i];','const x=T[i*2],y=T[i*2+1],s=S[i],b=H?H[i]:0.6;',1)
    s=s.replace('o.position.set(x,0.6+2.6*s+2.2*s,-y)','o.position.set(x,b+2.6*s+2.2*s,-y)',1)
if 'addHill(h,' not in s:
    k='for(const b of D.boxes||[])'
    assert k in s
    s=s.replace(k,'for(const h of D.hills||[])addHill(h,G(h.g));\n '+k,1)
o="groups[b.dataset.k].visible=on;render()"
if o in s:s=s.replace(o,"groups[b.dataset.k].visible=on;if(b.dataset.k==='trees')hillTrees.forEach(t=>t.visible=on);render()",1)
s=s.replace('hồ cảnh quan, kênh Ngòi Con Tên','núi Rùa (đồi rừng, chiều cao 30 m là giả định), hồ cảnh quan quanh núi, kênh Ngòi Con Tên',1)
open(p,'w').write(s);print(p,'addHill' in s,'hillTrees.forEach' in s)
