import pickle,json,numpy as np,cv2
from shapely.geometry import Polygon
from shapely.affinity import translate
from shapely.ops import unary_union
X0,X1,Y0,Y1=-2700,1900,-850,1960; R=1.0
G=pickle.load(open('in/geom.pkl','rb'))
ranh=translate(G['P']['V_Ranh gioi QH'][0],-411180,-2336910)
res={}
for name in ('blue','green','teal'):
    m=cv2.imread(f'pdf/m_{name}.png',0)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    cs,hier=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    polys=[]
    for i,c in enumerate(cs):
        if hier[0][i][3]!=-1: continue
        a=cv2.contourArea(c)
        if a<150: continue
        mask=np.zeros_like(m); cv2.drawContours(mask,[c],-1,255,-1)
        dens=(m[mask>0]>0).mean()
        if dens<0.55: continue
        c2=cv2.approxPolyDP(c,1.2,True)
        p=Polygon([(X0+q[0][0]*R, Y1-q[0][1]*R) for q in c2]).buffer(0)
        if p.is_empty or ranh.buffer(25).intersection(p).area>0.2*p.area: continue
        polys.append(p)
    res[name]=polys
    print(name,len(polys),round(sum(p.area for p in polys)/1e4,1),'ha')
pickle.dump(res,open('in/gd1poly.pkl','wb'))
