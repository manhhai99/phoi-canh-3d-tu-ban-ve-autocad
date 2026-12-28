# Gắn lớp quy hoạch vùng vào viewer + model (python3 patch_viewer.py <thư mục dự án> qh.json qh_viewer.js)
import sys, json
d, qf, jf = sys.argv[1:4]
D = json.load(open(d + '/model.json')); D['qhv'] = json.load(open(qf))
json.dump(D, open(d + '/model.json', 'w'), separators=(',', ':'))
s = open(d + '/index.html').read()
if 'function addQH' not in s:
    s = s.replace("trees:new THREE.Group(),lines", "trees:new THREE.Group(),qh:new THREE.Group(),lines", 1)
    s = s.replace("D.trees.forEach((T,i)=>{n+=addTrees(T,D.tscale[i],groups.trees)});", "D.trees.forEach((T,i)=>{n+=addTrees(T,D.tscale[i],groups.trees)});\n if(D.qhv)addQH(D.qhv);", 1)
    s = s.replace("['Đường ngoài KCN','ext']", "['Đường ngoài KCN','ext'],['Quy hoạch vùng, sân bay','qh']", 1)
    s = s.replace("function boxGeo(", open(jf).read() + "\nfunction boxGeo(", 1)
    s = s.replace(" 'ĐT.287 và ĐT.291':", " 'Cảng HKQT Gia Bình':[2300,-12600,2600,5800,-9100,0],\n 'Nhà ga Gia Bình':[4700,-10150,520,5650,-9330,10],\n 'Sông Đuống':[2500,-6200,1500,4000,-2300,0],\n 'Toàn vùng quy hoạch':[1500,-19000,9000,1500,-3000,0],\n 'ĐT.287 và ĐT.291':", 1)
    for k in ["trees:new THREE.Group(),qh:", "if(D.qhv)addQH", "'Quy hoạch vùng, sân bay'", "function addQH", "'Cảng HKQT Gia Bình'"]:
        assert k in s, k
open(d + '/index.html', 'w').write(s)
print('ok')
