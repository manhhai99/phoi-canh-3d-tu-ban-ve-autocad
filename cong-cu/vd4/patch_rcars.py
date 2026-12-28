# xe trên cầu cạn (D.rcars = [x,y,góc,z,...])
import sys
for p in sys.argv[1:]:
    s=open(p).read()
    if 'D.rcars' in s:print(p,'had');continue
    a="o.position.set(x,0.95,-y);o.rotation.set(0,a,0);o.updateMatrix();body.setMatrixAt(i,o.matrix)"
    b="const zc=C.Z?C.Z[i]:0;o.position.set(x,0.95+zc,-y);o.rotation.set(0,a,0);o.updateMatrix();body.setMatrixAt(i,o.matrix)"
    c="o.position.set(x-Math.cos(a)*0.3,1.65,-y+Math.sin(a)*0.3)";d="o.position.set(x-Math.cos(a)*0.3,1.65+zc,-y+Math.sin(a)*0.3)"
    e="addVehicles(D.cars||[],D.trucks||[],D.buses||[]);"
    f=e+"if(D.rcars&&D.rcars.length){const C=[],Z=[];for(let i=0;i<D.rcars.length;i+=4){C.push(D.rcars[i],D.rcars[i+1],D.rcars[i+2]);Z.push(D.rcars[i+3])}C.Z=Z;addVehicles(C,[],[])}"
    assert a in s and c in s and e in s,p
    s=s.replace(a,b,1).replace(c,d,1).replace(e,f,1);open(p,'w').write(s);print(p,'ok')
