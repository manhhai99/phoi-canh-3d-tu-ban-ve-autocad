import ezdxf,pickle,collections,sys
sys.path.insert(0,'.')
from ezdxf import path as zpath
from shapely.geometry import Polygon
from pyproj import Transformer
OX,OY=411180.0,2336910.0
tr1=Transformer.from_crs("+proj=tmerc +lat_0=0 +lon_0=105.5 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m +no_defs","+proj=tmerc +lat_0=0 +lon_0=107 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m +no_defs",always_xy=True)
doc=ezdxf.readfile('qv/in.dxf'); msp=doc.modelspace()
def ok(x,y): return 540000<x<600000 and 2320000<y<2360000
def T(x,y):
    x,y=tr1.transform(x,y); return (x-OX,y-OY)
H=collections.defaultdict(list); P=collections.defaultdict(list); L=collections.defaultdict(list); LB=[]; TX=[]
def ents(es,m=None):
    for e in es:
        if e.dxftype()=='INSERT' and e.dxf.layer not in ('Sdd',) and e.dxf.name.lower().find('ky hieu')<0:
            try: yield from ents(e.virtual_entities())
            except Exception: pass
        else: yield e
for e in ents(msp):
    t=e.dxftype(); lay=e.dxf.layer
    try:
     if t=='HATCH':
        ps=zpath.from_hatch(e); rings=[]
        for p in ps:
            v=list(p.flattening(0.3))
            if len(v)>2 and ok(v[0].x,v[0].y): rings.append(Polygon([T(q.x,q.y) for q in v]).buffer(0))
        rings.sort(key=lambda g:-g.area); g=None
        for r in rings:
            if g is None: g=r
            elif g.contains(r.representative_point()): g=g.difference(r)
            else: g=g.union(r)
        if g is not None and g.area>1: H[lay].append(g)
     elif t in ('LWPOLYLINE','LINE','ARC','POLYLINE','SPLINE','CIRCLE','ELLIPSE'):
        v=list(zpath.make_path(e).flattening(0.4))
        if len(v)<2 or not ok(v[0].x,v[0].y): continue
        pts=[T(q.x,q.y) for q in v]
        if t in('LWPOLYLINE','POLYLINE') and e.is_closed and len(pts)>2: P[lay].append(Polygon(pts).buffer(0))
        L[lay].append(pts)
     elif t=='INSERT':
        a={q.dxf.tag:q.dxf.text for q in e.attribs}
        if ok(e.dxf.insert.x,e.dxf.insert.y): LB.append(dict(xy=T(e.dxf.insert.x,e.dxf.insert.y),layer=lay,name=e.dxf.name,**a))
     elif t in('TEXT','MTEXT'):
        p=e.dxf.insert
        if ok(p.x,p.y): TX.append((T(p.x,p.y),lay,e.plain_text() if t=='MTEXT' else e.dxf.text))
    except Exception as ex: pass
pickle.dump(dict(H=dict(H),P=dict(P),L=dict(L),LB=LB,TX=TX),open('qv/sdd.pkl','wb'))
for k,v in sorted(H.items(),key=lambda x:-sum(g.area for g in x[1])): print('H',k,len(v),round(sum(g.area for g in v)/1e4,2))
for k,v in sorted(L.items(),key=lambda x:-len(x[1]))[:60]: print('L',k,len(v),len(P.get(k,[])))
import numpy as np
A=np.array([p for v in L.values() for l in v for p in l]); print(A.min(0),A.max(0))
print(len(LB),len(TX))
