import pickle,numpy as np,math
from shapely.geometry import LineString,box,Point,MultiLineString
from shapely.strtree import STRtree
from shapely.ops import linemerge
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-2450,-60,-650,2150)
raw=[LineString(l) for k in ('03.VD','02.MN') for l in D['L'].get(k,[]) if len(l)>1]
raw=[c.intersection(B) for c in raw if c.intersects(B)]
raw=[g for c in raw for g in getattr(c,'geoms',[c]) if g.geom_type=='LineString' and g.length>2]
# dedupe near-identical lines (03.VD and 02.MN coincide)
raw.sort(key=lambda g:-g.length); kept=[]; tk=[]
for g in raw:
    dup=False
    for k in kept:
        if k.length>=g.length*0.9 and k.buffer(0.35).contains(g): dup=True;break
    if not dup: kept.append(g)
M=linemerge(MultiLineString(kept)); C=[g for g in getattr(M,'geoms',[M]) if g.length>5]
print('raw',len(raw),'kept',len(kept),'merged',len(C))
tr=STRtree(C)
def tang(c,d):
    a=c.interpolate(max(0,d-1));b=c.interpolate(min(c.length,d+1));t=np.array([b.x-a.x,b.y-a.y]);return t/(np.linalg.norm(t)+1e-9)
AQL=LineString([(-2000,-60),(-1560,1000),(-1460,1250),(-1400,1450),(-1370,1700),(-1345,2150)])
AVD=LineString([(-2450,1425),(-1415,1462),(-650,1525)])
runs=[]
for ci,c in enumerate(C):
    n=max(2,int(c.length//2.0)+1); ds=np.linspace(0,c.length,n)
    for side in (1,-1):
        cur=None
        for d in ds:
            p=c.interpolate(d); t=tang(c,d); nrm=np.array([-t[1],t[0]])*side
            best=None
            for j in tr.query(p.buffer(21)):
                j=int(j)
                if j==ci: continue
                o=C[j]; sj=o.project(p); q=o.interpolate(sj); v=np.array([q.x-p.x,q.y-p.y]); dd=np.linalg.norm(v)
                if dd<2.0 or dd>21: continue
                if v@nrm<0.95*dd: continue
                if abs(tang(o,sj)@t)<0.95: continue
                if best is None or dd<best[0]: best=(dd,j,q)
            ok=False
            if best:
                if 6.0<=best[0]<=19.5: ok=True
                elif best[0]>=3.0:
                    m=Point((p.x+best[2].x)/2,(p.y+best[2].y)/2)
                    for A in (AQL,AVD):
                        if A.distance(m)<26: ok=True
            j=best[1] if ok else None
            if cur and (j!=cur['j']):
                if len(cur['pts'])>=4: runs.append(cur)
                cur=None
            if ok:
                if cur is None: cur=dict(i=ci,j=j,pts=[],w=[],a=[],b=[])
                cur['pts'].append(((p.x+best[2].x)/2,(p.y+best[2].y)/2)); cur['w'].append(best[0]); cur['a'].append((p.x,p.y)); cur['b'].append((best[2].x,best[2].y))
        if cur and len(cur['pts'])>=4: runs.append(cur)
# dedupe: a run (i,j) and (j,i) describe same strip; keep the longer
best={}
for r in runs:
    k=(min(r['i'],r['j']),max(r['i'],r['j']))
    best.setdefault(k,[]).append(r)
R=[]
for k,rs in best.items():
    # keep runs from the side with greater total length
    side_i=[r for r in rs if r['i']==k[0]]; side_j=[r for r in rs if r['i']==k[1]]
    sel=side_i if sum(len(r['pts']) for r in side_i)>=sum(len(r['pts']) for r in side_j) else side_j
    R+=sel
print('runs',len(R))
pickle.dump(dict(C=[list(c.coords) for c in C],R=R),open('qv/br.pkl','wb'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(30,34))
for c in C: x,y=c.xy; ax.plot(x,y,'0.6',lw=.4)
for k,r in enumerate(R):
    a=np.array(r['a']);b=np.array(r['b']); poly=np.r_[a,b[::-1]]
    col=plt.cm.tab20(k%20); ax.fill(poly[:,0],poly[:,1],color=col,alpha=.55,lw=0)
    m=r['pts'][len(r['pts'])//2]; ax.text(m[0],m[1],str(k),fontsize=7)
ax.set_aspect('equal');ax.set_xlim(-2450,-650);ax.set_ylim(-60,2150)
plt.savefig('qv/br.png',dpi=40,bbox_inches='tight')
