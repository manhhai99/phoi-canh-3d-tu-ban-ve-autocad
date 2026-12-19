import pickle,numpy as np,json
from shapely.geometry import LineString,box,Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-9200,-300,-2440,3000)
C=[]
for l in D['L'].get('03.VD',[]):
    if len(l)<2: continue
    c=LineString(l)
    if c.intersects(B):
        x=c.intersection(B)
        C+=[g for g in getattr(x,'geoms',[x]) if g.geom_type=='LineString' and g.length>5]
tr=STRtree(C)
def tang(c,d):
    a=c.interpolate(max(0,d-1));b=c.interpolate(min(c.length,d+1));t=np.array([b.x-a.x,b.y-a.y]);return t/(np.linalg.norm(t)+1e-9)
Q=[]
for ci,c in enumerate(C):
    ds=np.linspace(0,c.length,max(2,int(c.length//4)+1))
    for side in (1,-1):
        prev=None
        for d in ds:
            p=c.interpolate(d);t=tang(c,d);nrm=np.array([-t[1],t[0]])*side;best=None
            for j in tr.query(p.buffer(21)):
                j=int(j)
                if j==ci: continue
                o=C[j];sj=o.project(p);q=o.interpolate(sj);v=np.array([q.x-p.x,q.y-p.y]);dd=np.linalg.norm(v)
                if dd<2.5 or dd>21 or v@nrm<0.93*dd or abs(tang(o,sj)@t)<0.93: continue
                if best is None or dd<best[0]: best=(dd,j,q)
            cur=(p,best) if best and 6<=best[0]<=19.5 else None
            if prev and cur and prev[1][1]==cur[1][1] and ci<cur[1][1]:
                Q.append(Polygon([(prev[0].x,prev[0].y),(p.x,p.y),(cur[1][2].x,cur[1][2].y),(prev[1][2].x,prev[1][2].y)]).buffer(0.1))
            prev=cur
G=unary_union(Q).buffer(-0.05)
L=[]
for g in getattr(G,'geoms',[G]):
    if g.area<20: continue
    g=g.simplify(0.2)
    L.append(dict(g=3,k='road',h=0.33,r=[[round(v,1) for p in g.exterior.coords[:-1] for v in p]]+[[round(v,1) for p in h.coords[:-1] for v in p] for h in g.interiors]))
json.dump(L,open('qv/vd4w.json','w'))
print(len(Q),len(L),round(G.area/1e4,1))
