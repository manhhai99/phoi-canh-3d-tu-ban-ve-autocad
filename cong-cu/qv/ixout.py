import pickle,numpy as np,math,json,random
from shapely.geometry import Polygon,Point,mapping
from shapely.strtree import STRtree
from shapely.ops import unary_union
random.seed(11)
d=pickle.load(open('qv/ixz.pkl','rb'))
Q=d['Q'];zq=d['z'];VZ=d['VZ'];dirs=d['dirs']
k=lambda v:(round(v[0],2),round(v[1],2))
P=[Polygon(q) for q in Q]
vz=[[VZ[k(v)] for v in q] for q in Q]
T=STRtree(P)
GTH=0.25
ground=[i for i in range(len(Q)) if max(vz[i])<GTH]
elev=[i for i in range(len(Q)) if max(vz[i])>=GTH]
def zat(i,p):
    # bilinear-ish: inverse distance of 4 vertices
    w=[1/(math.hypot(p[0]-v[0],p[1]-v[1])+.3) for v in Q[i]]; return sum(a*b for a,b in zip(w,vz[i]))/sum(w)
R=lambda v,n=1:round(float(v),n)
ramps=[];piers=[];dcars=[];cars=[]
cells=set()
for i in elev:
    q=Q[i];c=np.mean(q,0)
    fl=0
    for bit,(a,b) in ((1,(0,1)),(2,(2,3))):
        m=((q[a][0]+q[b][0])/2,(q[a][1]+q[b][1])/2); zm=(vz[i][a]+vz[i][b])/2
        o=np.array(m)-c; o/=np.linalg.norm(o)+1e-9; s=(m[0]+o[0]*1.3,m[1]+o[1]*1.3); sp=Point(s)
        inner=False
        for j in T.query(sp):
            j=int(j)
            if j!=i and P[j].contains(sp) and abs(zat(j,s)-zm)<1.0: inner=True;break
        if not inner: fl|=bit
    ramps.append([R(v) for v,zz in zip(q,vz[i]) for v in (v[0],v[1],zz-0.15)]+[fl])
    ramps[-1]=[x for vv,zz in zip(q,vz[i]) for x in (R(vv[0]),R(vv[1]),R(zz-0.15,2))]+[fl]
    zc=float(np.mean(vz[i]))
    if min(vz[i])>4.5:
        cell=(int(c[0]//22),int(c[1]//22),int(zc//4))
        if cell not in cells:
            pc=Point(c); ok=True
            for j in T.query(pc.buffer(1.2)):
                j=int(j)
                if j!=i and P[j].distance(pc)<1.2 and zat(j,c)<zc-2: ok=False;break
            if ok: cells.add(cell); piers.append([R(c[0]),R(c[1]),R(zc-0.15,2)])
    if random.random()<.035:
        a=math.degrees(math.atan2(dirs[i][1],dirs[i][0]))+(180 if random.random()<.5 else 0)
        dcars.append([R(c[0]),R(c[1]),R(zc+0.3,2),R(a)])
for i in ground:
    if random.random()<.025:
        c=np.mean(Q[i],0); a=math.degrees(math.atan2(dirs[i][1],dirs[i][0]))+(180 if random.random()<.5 else 0)
        cars+= [R(c[0]),R(c[1]),R(a)]
G=unary_union([P[i].buffer(0.08,join_style=2) for i in ground]).buffer(-0.04,join_style=2)
layers=[]
for g in getattr(G,'geoms',[G]):
    if g.area<4: continue
    g=g.simplify(0.15)
    rings=[[R(v) for p in g.exterior.coords[:-1] for v in p]]+[[R(v) for p in h.coords[:-1] for v in p] for h in g.interiors if Polygon(h).area>2]
    layers.append(dict(g=3,k='road',h=0.33,r=rings))
FP=unary_union([p.buffer(2.5) for p in P]).buffer(-0.5)
dcar_flat=[x for c in dcars for x in c]
out=dict(layers=layers,ramps=ramps,rpiers=piers,dcars=dcar_flat,cars=cars)
json.dump(out,open('qv/nutgiao.json','w'),separators=(',',':'))
pickle.dump(FP,open('qv/nutgiao_fp.pkl','wb'))
print('ground',len(ground),'elev',len(elev),'layers',len(layers),'piers',len(piers),'dcars',len(dcars),'cars',len(cars)//3, 'FP ha',round(FP.area/1e4,1))
import os;print(os.path.getsize('qv/nutgiao.json')//1024,'KB')
