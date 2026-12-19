import pickle,numpy as np,math
from shapely.geometry import LineString,box,Point,Polygon
from shapely.strtree import STRtree
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-2450,-60,-650,2150)
C=[LineString(l) for k in ('03.VD','02.MN') for l in D['L'].get(k,[]) if len(l)>1]
C=[c.intersection(B) for c in C if c.intersects(B)]
C=[g for c in C for g in getattr(c,'geoms',[c]) if g.geom_type=='LineString' and g.length>5]
tr=STRtree(C)
def tang(c,d):
    a=c.interpolate(max(0,d-1));b=c.interpolate(min(c.length,d+1));t=np.array([b.x-a.x,b.y-a.y]);return t/(np.linalg.norm(t)+1e-9)
Q=[]   # (pA,pB,qB,qA, w, (ci,j))
STEP=3.0
for ci,c in enumerate(C):
    n=max(2,int(c.length//STEP)+1); ds=np.linspace(0,c.length,n)
    for side in (1,-1):
        prev=None
        for d in ds:
            p=c.interpolate(d); t=tang(c,d); nrm=np.array([-t[1],t[0]])*side
            best=None
            for j in tr.query(p.buffer(21)):
                j=int(j)
                if j==ci: continue
                o=C[j]; sj=o.project(p); q=o.interpolate(sj); v=np.array([q.x-p.x,q.y-p.y]); dd=np.linalg.norm(v)
                if dd<2.5 or dd>21: continue
                if v@nrm<0.93*dd: continue
                if abs(tang(o,sj)@t)<0.93: continue
                if best is None or dd<best[0]: best=(dd,j,q)
            cur=(p,best) if (best and 6.2<=best[0]<=19.5) else None
            if prev and cur and prev[1][1]==cur[1][1] and ci<cur[1][1]:
                Q.append(((prev[0].x,prev[0].y),(p.x,p.y),(cur[1][2].x,cur[1][2].y),(prev[1][2].x,prev[1][2].y),(prev[1][0]+cur[1][0])/2,(ci,cur[1][1])))
            prev=cur
print('quads',len(Q))
pickle.dump(dict(C=[list(c.coords) for c in C],Q=Q),open('qv/ixq.pkl','wb'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(24,28))
cm=plt.cm.turbo
for q in Q:
    xs,ys=zip(*q[:4]); ax.fill(xs,ys,color=cm((q[4]-6)/14),lw=0)
for c in C: x,y=c.xy; ax.plot(x,y,'k',lw=.3)
ax.set_aspect('equal');plt.savefig('qv/ixq.png',dpi=50,bbox_inches='tight')
