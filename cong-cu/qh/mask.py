# Vùng có ảnh vệ tinh (pixel khác màu nền xám) -> polygon toạ độ local
import json,sys,pickle,numpy as np,cv2
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union
mdir,out=sys.argv[1],sys.argv[2]
D=json.load(open(mdir+'/model.json'))
X0,X1,Y0,Y1,R=-12000,16000,-14000,9000,20.0
W,H=int((X1-X0)/R),int((Y1-Y0)/R);M=np.zeros((H,W),np.uint8)
for t in D['tilesLo']+D['tiles']:
    c=t['c'];im=np.array(Image.open(mdir+'/'+t['f']).convert('RGB')).astype(int)
    v=(np.abs(im-[150,160,151]).sum(2)>12).astype(np.uint8)
    x0,x1,y1,y0=c[0][0],c[1][0],c[0][1],c[2][1]
    w,h=int((x1-x0)/R),int((y1-y0)/R)
    v=cv2.resize(v,(w,h),interpolation=cv2.INTER_NEAREST)
    i,j=int((Y1-y1)/R),int((x0-X0)/R)
    M[i:i+h,j:j+w]|=v
M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
cs,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
ps=[Polygon([(X0+(p[0][0]+.5)*R,Y1-(p[0][1]+.5)*R) for p in c]) for c in cs if len(c)>=3]
m=unary_union([p.buffer(0) for p in ps if p.area>1e6]).simplify(15)
pickle.dump(m,open(out,'wb'));print(m.area/1e6,'km2',m.bounds)
