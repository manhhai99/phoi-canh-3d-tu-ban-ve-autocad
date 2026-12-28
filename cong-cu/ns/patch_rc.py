# Mái nhà thật: màu lấy từ ảnh (b.rc)
import sys
p=sys.argv[1];s=open(p).read()
o="const rf=b.t==='ind'?"
if 'RCM[' not in s:
    assert o in s
    s=s.replace(o,"const rf=b.rc?(RCM[b.rc]||(RCM[b.rc]=new THREE.MeshStandardMaterial({color:b.rc,roughness:.55,metalness:.1}))):b.t==='ind'?",1)
    s=s.replace("function build(D){","const RCM={};\nfunction build(D){",1)
open(p,'w').write(s);print(p,'RCM[' in s)
