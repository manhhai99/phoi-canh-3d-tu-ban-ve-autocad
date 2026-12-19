import ezdxf,collections,cv2,numpy as np,colorsys
from ezdxf import path as zpath
from pyproj import Transformer
tr=Transformer.from_crs("+proj=tmerc +lat_0=0 +lon_0=105.5 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m +no_defs","+proj=tmerc +lat_0=0 +lon_0=107 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m +no_defs",always_xy=True)
OX,OY=411180.0,2336910.0
doc=ezdxf.readfile('in/sdd1.dxf'); msp=doc.modelspace()
X0,Y0,X1,Y1=-2700,700,-1100,2300
cnt=collections.Counter(); out=collections.defaultdict(list)
for e in msp:
    t=e.dxftype()
    if t in('TEXT','MTEXT','INSERT','DIMENSION','HATCH','POINT'): continue
    try: P=zpath.make_path(e)
    except Exception: continue
    try: pts=[tr.transform(v.x,v.y) for v in P.flattening(0.5)]
    except Exception: continue
    pts=[(x-OX,y-OY) for x,y in pts]
    if len(pts)<2: continue
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    if max(xs)<X0 or min(xs)>X1 or max(ys)<Y0 or min(ys)>Y1: continue
    cnt[(e.dxf.layer,t)]+=1; out[e.dxf.layer].append(pts)
for k,v in sorted(cnt.items(),key=lambda x:-x[1]): print(k,v)
import pickle; pickle.dump(dict(out),open('r/nw_lines.pkl','wb'))
sc=1.0; im=np.full((int((Y1-Y0)*sc),int((X1-X0)*sc),3),255,np.uint8)
L=sorted(out); 
for i,l in enumerate(L):
    r,g,b=colorsys.hsv_to_rgb(i/len(L),.9,.7); c=(int(b*255),int(g*255),int(r*255))
    for pts in out[l]:
        a=np.array([[(x-X0)*sc,(Y1-y)*sc] for x,y in pts],np.int32); cv2.polylines(im,[a],False,c,1)
    cv2.putText(im,l,(10,20+14*i),0,.45,c,1)
cv2.imwrite('r/nw.png',im)
