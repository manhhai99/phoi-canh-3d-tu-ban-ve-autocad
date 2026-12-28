# Thay nút giao VĐ4 trong model.json bằng hình học từ VD4.dxf (ix5.pkl: tim đường, bề rộng, cao độ)
# python3 integ_ix.py model.json ix5.pkl
import sys,json,pickle,numpy as np
from shapely.geometry import Polygon,LineString,Point,box,MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
mp,ip=sys.argv[1],sys.argv[2]
D=json.load(open(mp));A,z,off=pickle.load(open(ip,'rb'))
BX=box(-2700,400,-500,2400)
segs=[]
for n,b in enumerate(A):
    zz=z[off[n]:off[n+1]]
    if len(b)<2:continue
    if not BX.contains(Point(b[len(b)//2,:2])):continue
    segs.append((b,zz))
segs.sort(key=lambda s:-len(s[0]))
def normals(b):
    d=np.gradient(b[:,:2],axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;return d,np.c_[-d[:,1],d[:,0]]
# dedupe on 1 m grid
gx0,gy0=-2700,400;GW,GH=2200,2000
cov=np.full((GH,GW),-99.0,np.float32)
import cv2
ramps=[];piers=[];foot=[];rc=[];gc=[]
rng=np.random.default_rng(7)
for b,zz in segs:
    d,nm=normals(b);w=np.clip(b[:,2],4,40)
    L=b[:,:2]+nm*(w[:,None]/2);R=b[:,:2]-nm*(w[:,None]/2)
    keep=np.ones(len(b),bool)
    for i in range(len(b)):
        cx,cy=int(b[i,0]-gx0),int(b[i,1]-gy0)
        if 0<=cx<GW and 0<=cy<GH and abs(cov[cy,cx]-zz[i])<1.0:keep[i]=False
    # paint coverage
    for i in range(len(b)-1):
        if not(keep[i] and keep[i+1]):continue
        poly=np.array([L[i],L[i+1],R[i+1],R[i]])-[gx0,gy0]
        cv2.fillPoly(cov,[poly.round().astype(np.int32)],float((zz[i]+zz[i+1])/2))
        el=max(zz[i],zz[i+1])>1.2
        ramps.append([round(float(v),2) for v in (L[i][0],L[i][1],zz[i],L[i+1][0],L[i+1][1],zz[i+1],R[i+1][0],R[i+1][1],zz[i+1],R[i][0],R[i][1],zz[i])]+[3 if el else 0])
        foot.append(Polygon([L[i],L[i+1],R[i+1],R[i]]).buffer(0.3))
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(b[:,:2],axis=0).T))]
    for t in np.arange(15,s[-1],32):
        i=int(np.searchsorted(s,t));i=min(i,len(b)-1)
        if not keep[i] or zz[i]<2.5:continue
        if w[i]>16:
            for o in(-w[i]/4,w[i]/4):p=b[i,:2]+nm[i]*o;piers.append([round(p[0],1),round(p[1],1),round(float(zz[i]),2)])
        else:piers.append([round(b[i,0],1),round(b[i,1],1),round(float(zz[i]),2)])
    # vehicles
    nl=max(1,int(w.mean()//3.6))
    for t in np.arange(rng.uniform(5,20),s[-1],rng.uniform(18,30)):
        i=min(int(np.searchsorted(s,t)),len(b)-1)
        if not keep[i]:continue
        lane=rng.integers(nl);o=(lane+0.5)*w[i]/nl-w[i]/2;p=b[i,:2]+nm[i]*o
        a=float(np.degrees(np.arctan2(d[i,1],d[i,0])))+(180 if (o>0) else 0)
        if zz[i]>0.3:rc+= [round(p[0],1),round(p[1],1),round(a,1),round(float(zz[i])+0.2,2)]
        else:gc+=[round(p[0],1),round(p[1],1),round(a,1)]
F=unary_union(foot)
core=F.buffer(22).intersection(BX)
hull=unary_union([Polygon(c) for c in [[(-2150,1020),(-1000,1020),(-1000,1880),(-2150,1880)]]]).intersection(F.convex_hull.buffer(5))
REP=unary_union([core,hull]);RP=prep(REP);F45=F.buffer(45)
# layers g3
DEL=[REP]
nl=[];cut=0
def rings(p):return [[round(v,1) for xy in list(p.exterior.coords)[:-1] for v in xy]]+[[round(v,1) for xy in list(h.coords)[:-1] for v in xy] for h in p.interiors]
for Ly in D['layers']:
    if Ly['g']==3 and Ly['k'] in('road','median','walk','grass','ballast'):
        rr=[np.array(r).reshape(-1,2) for r in Ly['r']]
        p=Polygon(rr[0],rr[1:]).buffer(0)
        if RP.intersects(p):
            pb=p.intersection(BX)
            fr=pb.intersection(F45).area/max(pb.area,1)
            q=p.difference(BX if fr>0.5 else REP);cut+=1;DEL.append(p.intersection(BX if fr>0.5 else REP))
            for part in (q.geoms if hasattr(q,'geoms') else [q]):
                if part.geom_type=='Polygon' and part.area>40:
                    L2=dict(Ly);L2['r']=rings(part.simplify(0.3));nl.append(L2)
            continue
    nl.append(Ly)
D['layers']=nl
qc=0
if D.get('qhv') and 'qroad' in D['qhv'].get('qh',{}):
    nq=[]
    for it in D['qhv']['qh']['qroad']:
        rr=[np.array(r).reshape(-1,2) for r in it]
        p=Polygon(rr[0],rr[1:]).buffer(0)
        if RP.intersects(p) or p.intersects(BX) and p.intersection(BX).intersection(F45).area>0.5*max(p.intersection(BX).area,1):
            pb=p.intersection(BX);fr=pb.intersection(F45).area/max(pb.area,1)
            q=p.difference(BX if fr>0.5 else REP);qc+=1
            for part in (q.geoms if hasattr(q,'geoms') else [q]):
                if part.geom_type=='Polygon' and part.area>40:nq.append(rings(part.simplify(0.3)))
            continue
        nq.append(it)
    D['qhv']['qh']['qroad']=nq
print('qroad cut',qc)
RD=prep(unary_union(DEL).buffer(3))
CB=box(-2150,1020,-1000,1880)
inR=lambda x,y:CB.contains(Point(x,y)) or RP.contains(Point(x,y)) or RD.contains(Point(x,y))
old_r=len(D.get('ramps',[]))
D['ramps']=[r for r in D.get('ramps',[]) if not BX.contains(Point(r[0],r[1]))]+ramps
D['rpiers']=[p for p in D.get('rpiers',[]) if not BX.contains(Point(p[0],p[1]))]+piers
def filt(arr,k):
    out=[]
    for i in range(0,len(arr),k):
        if not inR(arr[i],arr[i+1]):out+=arr[i:i+k]
    return out
D['cars']=filt(D['cars'],3)+gc;D['trucks']=filt(D['trucks'],4);D['buses']=filt(D['buses'],4)
D['rcars']=[v for v in D.get('rcars',[])]+rc
D['lights']=[l for l in D['lights'] if not inR(l[0],l[1])]
D['mk']=[c for c in D['mk'] if not inR(c[0],c[1])]
# đường điện nổi: bỏ đoạn x<-250 (đã đi ngầm)
nb=len(D['boxes'])
D['boxes']=[b for b in D['boxes'] if not(b['t']=='pylon' and b['c'][0]<-250 and 1100<b['c'][1]<1700)]
nw=len(D['wires'])
D['wires']=[w for w in D['wires'] if not((w[0]<-250 or w[3]<-250) and 1100<w[1]<1700)]
json.dump(D,open(mp,'w'),separators=(',',':'))
print('ramps',old_r,'->',len(D['ramps']),'piers',len(piers),'layers cut',cut,'pylons bỏ',nb-len(D['boxes']),'wires bỏ',nw-len(D['wires']),'rcars',len(rc)//4,'cars',len(gc)//3)
