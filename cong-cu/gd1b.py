import pickle,sys,numpy as np,cv2
sys.path.insert(0,'.')
import geo as GEO
from shapely.geometry import Polygon
from shapely.affinity import translate
d=pickle.load(open('pdf/draw.pkl','rb'))
def d2x(u,v): return ((v-GEO.Y0-GEO.dy)*GEO.s+GEO.cx-411180, (u-GEO.X0-GEO.dx)*GEO.s+GEO.cy-2336910)
X0,X1,Y0,Y1=-2700,1900,-850,1960; R=1.0
W,H=int((X1-X0)/R),int((Y1-Y0)/R)
def px(x,y): return (int((x-X0)/R),int((Y1-y)/R))
cls={'blue':[(0.0,0.29,0.59),(0.0,0.36,0.72),(0.16,0.48,0.82),(0.36,0.36,0.72)],
     'green':[(0.0,1.0,0.0),(0.22,0.87,0.0),(0.43,0.87,0.0),(0.0,0.72,0.0),(0.18,0.72,0.0)],
     'teal':[(0.0,0.59,0.44)]}
M={k:np.zeros((H,W),np.uint8) for k in cls}
for o in d:
    if not o[0] or len(o[4])<2: continue
    k=tuple(round(x,2) for x in o[0])
    for name,cs in cls.items():
        if k in cs:
            pts=np.array([px(*d2x(*q)) for q in o[4]],np.int32)
            cv2.polylines(M[name],[pts],False,255,1)
G=pickle.load(open('in/geom.pkl','rb'))
ranh=translate(G['P']['V_Ranh gioi QH'][0],-411180,-2336910)
out={}
for name in cls:
    m=cv2.morphologyEx(M[name],cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    cv2.imwrite(f'pdf/m_{name}.png',m)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    polys=[]
    for c in cs:
        a=cv2.contourArea(c)*R*R
        if a<300: continue
        c2=cv2.approxPolyDP(c,1.5,True)
        p=Polygon([(X0+q[0][0]*R, Y1-q[0][1]*R) for q in c2]).buffer(0)
        if p.is_empty or ranh.buffer(30).intersection(p).area>0.3*p.area: continue
        fill=a/ max(p.minimum_rotated_rectangle.area,1)
        polys.append((p,fill))
    out[name]=polys
    print(name,len(polys),sorted(int(p.area) for p,f in polys)[-15:])
pickle.dump(out,open('in/gd1poly.pkl','wb'))
