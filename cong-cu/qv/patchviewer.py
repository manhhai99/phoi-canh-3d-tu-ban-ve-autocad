import sys
for f in sys.argv[1:]:
    s=open(f).read(); n0=len(s)
    old="for(const T of tiles){const g=new THREE.BufferGeometry();\n  g.setAttribute('position',new THREE.Float32BufferAttribute(T.c.flatMap(([x,y])=>[x,0,-y]),3));"
    new="for(const T of [...(D.tilesLo||[]).map(t=>({...t,lo:1})),...tiles]){const g=new THREE.BufferGeometry();\n  g.setAttribute('position',new THREE.Float32BufferAttribute(T.c.flatMap(([x,y])=>[x,T.lo?-0.35:0,-y]),3));"
    if old in s: s=s.replace(old,new)
    elif 'D.tilesLo' not in s: print('tile pattern missing',f)
    old2="q(par,v[0],v[1],up(v[1]),up(v[0]));q(par,v[2],v[3],up(v[3]),up(v[2]))}"
    new2="const fl=r.length>12?r[12]:3;if(fl&1)q(par,v[0],v[1],up(v[1]),up(v[0]));if(fl&2)q(par,v[2],v[3],up(v[3]),up(v[2]))}"
    if old2 in s: s=s.replace(old2,new2)
    elif 'r.length>12' not in s: print('ramp pattern missing',f)
    open(f,'w').write(s); print(f,n0,len(s))
