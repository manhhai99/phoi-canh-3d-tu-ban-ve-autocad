import pickle,numpy as np,math
from shapely.geometry import LineString,box,Point
from shapely.strtree import STRtree
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-2500,-100,-600,2200)
C=[LineString(l) for k in ('03.VD',) for l in D['L'].get(k,[]) if len(l)>1]
C=[c for c in C if c.intersects(B) and c.length>5]
print('edges',len(C),'total km',round(sum(c.length for c in C)/1000,1))
tr=STRtree(C); H=[]
def tang(c,d):
    a=c.interpolate(max(0,d-1));b=c.interpolate(min(c.length,d+1));t=np.array([b.x-a.x,b.y-a.y]);return t/(np.linalg.norm(t)+1e-9)
for ci,c in enumerate(C):
    for d in np.arange(0,c.length,4):
        p=c.interpolate(d); t=tang(c,d); nrm=np.array([-t[1],t[0]])
        for side in (1,-1):
            best=99
            for j in tr.query(p.buffer(40)):
                if j==ci: continue
                o=C[j]; q=o.interpolate(o.project(p)); v=np.array([q.x-p.x,q.y-p.y]); dd=np.linalg.norm(v)
                if dd<0.3 or dd>40: continue
                if v@nrm*side<0.9*dd: continue
                if abs(tang(o,o.project(p))@t)<0.94: continue
                best=min(best,dd)
            H.append(best)
H=np.array(H); h,e=np.histogram(H[H<40],bins=80,range=(0,40))
for a,b in zip(e,h): print(round(a,1),b)
