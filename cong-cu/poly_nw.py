import pickle,cv2,numpy as np,random
from shapely.geometry import LineString,Polygon,box
from shapely.ops import unary_union,polygonize
out=pickle.load(open('r/nw_lines.pkl','rb'))
K=['V_GT_He duong','V_GT_long duong','V_GT PHAN CÁH']
L=[LineString(p) for k in K for p in out.get(k,[]) if len(p)>1]
clip=box(-1950,1050,-1150,1950)
U=unary_union([l.intersection(clip) for l in L]+[clip.exterior])
F=list(polygonize(U))
print(len(F))
X0,Y0,X1,Y1=-1950,1050,-1150,1950; sc=1.5
im=np.full((int((Y1-Y0)*sc),int((X1-X0)*sc),3),255,np.uint8)
res=[]
for f in F:
    th=2*f.area/max(f.length,1)
    res.append((f,th))
    col=(0,0,200) if th<5.5 else ((0,160,0) if th<9 else (220,220,220))
    a=np.array([[(x-X0)*sc,(Y1-y)*sc] for x,y in f.exterior.coords],np.int32)
    cv2.fillPoly(im,[a],col); cv2.polylines(im,[a],True,(0,0,0),1)
cv2.imwrite('r/faces.png',im)
pickle.dump(res,open('r/faces.pkl','wb'))
