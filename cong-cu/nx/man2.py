import json,pickle,numpy as np,sys
from shapely.geometry import box,Polygon
from shapely import affinity
out=pickle.load(open('m7.pkl','rb'))
def fr(cx,cy,th,u0,v1,s,b):
    t=np.radians(th);out_=[]
    for q in b:
        px0,py0,px1,py1=q[:4];U0,U1=u0+px0/s,u0+px1/s;V1,V0=v1-py0/s,v1-py1/s
        pts=[(U0,V0),(U1,V0),(U1,V1),(U0,V1)]
        out_.append(Polygon([(cx+u*np.cos(t)-v*np.sin(t),cy+u*np.sin(t)+v*np.cos(t)) for u,v in pts]))
    return out_
F=dict(cx=-4149,cy=4031,th=-37.5)
B6=[(-920,780,[[150,298,192,425],[640,295,700,400],[700,270,774,385],[612,440,698,575],[545,580,585,668],[590,580,630,668],[632,582,672,665],[592,25,662,70]]),
    (-80,780,[[418,385,510,435]]),
    (-920,20,[[55,50,110,165],[170,45,230,165],[530,170,625,270],[555,605,600,715]]),
    (-80,20,[[70,80,165,165],[255,50,340,190],[340,75,375,190],[140,445,210,560]])]
for u0,v1,b in B6:
    for p in fr(F['cx'],F['cy'],F['th'],u0,v1,0.9,b):out.append(dict(g=6,geom=p,src='man',h=None,nf=None))
W4=[(-5500,38,-5394,212),(-5362,38,-5252,212),(-5500,-106,-5394,30),(-5362,-106,-5252,30),(-4900,69,-4831,200,8),(-5494,262,-5415,350),
    (-6331,688,-6150,825,24),(-6369,825,-6144,881,8),(-6125,700,-6078,905,15),(-6125,930,-6080,1160,12),(-6125,250,-5950,325,8),(-6562,919,-6387,1031,10),(-6669,475,-6531,525,10)]
for w in W4:out.append(dict(g=4,geom=box(*w[:4]),src='man',h=w[4] if len(w)>4 else None,nf=None))
pickle.dump(out,open('man_all.pkl','wb'));print(len(out))
