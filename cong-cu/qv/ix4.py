import pickle,numpy as np,math,json,random
from shapely.geometry import LineString,box,Point,Polygon,mapping
from shapely.strtree import STRtree
from shapely.ops import unary_union
import scipy.sparse as sp, scipy.sparse.linalg as spl
random.seed(7)
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-2450,-60,-650,2150)
C=[];SRC=[]
for k in ('03.VD','02.MN'):
    for l in D['L'].get(k,[]):
        if len(l)<2: continue
        c=LineString(l)
        if not c.intersects(B): continue
        c=c.intersection(B)
        for g in getattr(c,'geoms',[c]):
            if g.geom_type=='LineString' and g.length>5: C.append(g); SRC.append(k)
V3=[c for c,s in zip(C,SRC) if s=='03.VD']; t3=STRtree(V3)
keep=[]
for c,s in zip(C,SRC):
    if s=='02.MN':
        bb=c.buffer(0.45)
        if any(bb.contains(V3[int(j)]) or V3[int(j)].buffer(0.45).contains(c) for j in t3.query(bb)): continue
    if s=='02.MN' and any(Point(cx,cy).buffer(48).contains(c) for cx,cy in ((-1335,1387),(-1500,1385))): continue
    keep.append((c,s))
C=[c for c,s in keep]; SRC=[s for c,s in keep]
print('lines',len(C),SRC.count('03.VD'))
tr=STRtree(C)
AQL=LineString([(-2000,-60),(-1560,1000),(-1460,1250),(-1400,1450),(-1370,1700),(-1345,2150)])
AVD=LineString([(-2450,1425),(-1415,1462),(-650,1525)])
X=Point(-1412,1458)
def tang(c,d):
    a=c.interpolate(max(0,d-1));b=c.interpolate(min(c.length,d+1));t=np.array([b.x-a.x,b.y-a.y]);return t/(np.linalg.norm(t)+1e-9)
def axdir(A,p):
    return tang(A,A.project(p))
Q=[]
for ci,c in enumerate(C):
    n=max(2,int(c.length//3.0)+1); ds=np.linspace(0,c.length,n)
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
            ok=False
            if best and best[0]>=3.0:
                m=Point((p.x+best[2].x)/2,(p.y+best[2].y)/2)
                nearax=any(A.distance(m)<24 and abs(axdir(A,m)@t)>0.985 for A in (AQL,AVD))
                if 6.2<=best[0]<=19.5 and (SRC[ci]=='03.VD' or SRC[best[1]]=='03.VD'): ok=True
                elif nearax and best[0]<=19.5: ok=True
            cur=(p,best) if ok else None
            if prev and cur and prev[1][1]==cur[1][1] and ci<cur[1][1]:
                Q.append([(prev[0].x,prev[0].y),(p.x,p.y),(cur[1][2].x,cur[1][2].y),(prev[1][2].x,prev[1][2].y)])
            prev=cur
P=[Polygon(q) for q in Q]
keep=[i for i,g in enumerate(P) if g.is_valid and g.area>1.5]
Q=[Q[i] for i in keep];P=[P[i] for i in keep];N=len(Q)
cen=np.array([[g.centroid.x,g.centroid.y] for g in P])
dirs=[]
for q in Q:
    t=np.array([q[1][0]-q[0][0]+q[2][0]-q[3][0],q[1][1]-q[0][1]+q[2][1]-q[3][1]]);dirs.append(t/(np.linalg.norm(t)+1e-9))
dirs=np.array(dirs)
print('quads',N)
T=STRtree(P)
rows=[];cols=[];cross=[]
for i,g in enumerate(P):
    for j in T.query(g.buffer(0.6)):
        j=int(j)
        if j<=i: continue
        dt=abs(dirs[i]@dirs[j])
        if dt>0.97:
            if g.distance(P[j])<0.6: rows.append(i);cols.append(j)
        elif g.intersects(P[j]) and g.intersection(P[j]).area>1.0: cross.append((i,j))
print('links',len(rows),'crossings',len(cross))
A=sp.coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(N,N)).tocsr();A=A+A.T
ncomp,lab=sp.csgraph.connected_components(A) if hasattr(sp,'csgraph') else (None,None)
import scipy.sparse.csgraph as csg
ncomp,lab=csg.connected_components(A)
print('components',ncomp)
fix={}
dX=np.hypot(cen[:,0]-X.x,cen[:,1]-X.y)
main=np.zeros(N,int)
for i in range(N):
    p=Point(cen[i])
    if AQL.distance(p)<22 and abs(axdir(AQL,p)@dirs[i])>0.985: main[i]=1; fix[i]=0.0
    elif AVD.distance(p)<22 and abs(axdir(AVD,p)@dirs[i])>0.985:
        main[i]=2; s=abs(AVD.project(p)-AVD.project(X))
        fix[i]=9.0 if s<260 else max(0.0,9.0*(1-(s-260)/420))
    elif dX[i]>720: fix[i]=0.0
# components with no fixed node -> 0
for c in range(ncomp):
    idx=np.where(lab==c)[0]
    if not any(i in fix for i in idx):
        for i in idx: fix[i]=0.0
def solve(fix):
    Lp=sp.diags(np.asarray(A.sum(1)).ravel())-A
    F=np.array(sorted(fix)); U=np.setdiff1d(np.arange(N),F)
    z=np.zeros(N); z[F]=[fix[i] for i in F]
    if len(U):
        Luu=Lp[U][:,U].tocsc(); b=-Lp[U][:,F]@z[F]
        z[U]=spl.spsolve(Luu+sp.eye(len(U))*1e-9,b)
    return z
PINS=[(-1574,1456,77,16.5),(-1234,1480,93,16.5),(-1390,1612,0,16.5),(-1276,1583,129,2.0),(-1261,1580,132,2.0),(-1257,1585,150,9.0),(-1285,1590,158,9.0),(-1268,1578,158,9.0),(-1262,1560,140,16.5),(-1520,1600,20,16.5),(-1390,1640,0,8.0)]
for (px,py,pa,pz) in PINS:
    for i in range(N):
        if math.hypot(cen[i,0]-px,cen[i,1]-py)<14:
            ai=math.degrees(math.atan2(dirs[i,1],dirs[i,0]))%180; da=abs(ai-pa)%180; da=min(da,180-da)
            if da<14 and not main[i]: fix[i]=pz
z=solve(fix)
bad=[]
for i,j in cross:
    m=(cen[i]+cen[j])/2
    if math.hypot(m[0]+1620,m[1]-813)<25: continue
    if abs(z[i]-z[j])<6.0: bad.append((round(m[0]),round(m[1]),round(z[i],1),round(z[j],1)))
print('conflicts',len(bad)); 
import collections
print(collections.Counter((b[0]//20*20,b[1]//20*20) for b in bad).most_common(20))
z=solve(fix)
# vertex heights: average of quads sharing vertex
from collections import defaultdict
vz=defaultdict(list)
for i,q in enumerate(Q):
    for v in q: vz[(round(v[0],2),round(v[1],2))].append(z[i])
VZ={k:float(np.mean(v)) for k,v in vz.items()}
pickle.dump(dict(Q=Q,z=z,VZ=VZ,cross=cross,main=main,dirs=dirs,lab=lab),open('qv/ixz.pkl','wb'))
# grade check
g=[]
for r,c in zip(rows,cols):
    d=np.linalg.norm(cen[r]-cen[c])
    if d>1: g.append(abs(z[r]-z[c])/d)
g=np.array(g);print('max grade',np.percentile(g,[50,95,99,100]).round(3),'zmax',z.max().round(1))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(24,28))
order=np.argsort(z)
for i in order:
    xs,ys=zip(*Q[i]); ax.fill(xs,ys,color=plt.cm.viridis(min(z[i]/20,1)),lw=0)
sm=plt.cm.ScalarMappable(cmap='viridis',norm=plt.Normalize(0,20));plt.colorbar(sm,ax=ax,shrink=.4)
ax.set_aspect('equal');plt.savefig('qv/ixz4.png',dpi=50,bbox_inches='tight')
