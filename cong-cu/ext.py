import ezdxf,pickle,collections
from ezdxf import path as zpath
from shapely.geometry import Polygon
doc=ezdxf.readfile('in/ktcq.dxf'); msp=doc.modelspace()
H=collections.defaultdict(list)
for h in msp.query('HATCH'):
    try: ps=zpath.from_hatch(h)
    except Exception: continue
    for p in ps:
        pts=[(v.x,v.y) for v in p.flattening(0.3)]
        if len(pts)>2:
            g=Polygon(pts).buffer(0)
            if g.area>1: H[h.dxf.layer].append(g)
P=collections.defaultdict(list)
for e in msp.query('LWPOLYLINE'):
    if e.closed:
        pts=[(v.x,v.y) for v in zpath.make_path(e).flattening(0.3)]
        if len(pts)>2:
            g=Polygon(pts).buffer(0)
            if g.area>1: P[e.dxf.layer].append(g)
I=collections.defaultdict(list)
for e in msp.query('INSERT'):
    I[(e.dxf.layer,e.dxf.name)].append((e.dxf.insert.x,e.dxf.insert.y,e.dxf.rotation,e.dxf.xscale))
L=collections.defaultdict(list)
for e in msp.query('LWPOLYLINE LINE ARC'):
    try: pts=[(v.x,v.y) for v in zpath.make_path(e).flattening(0.5)]
    except Exception: continue
    if len(pts)>1: L[e.dxf.layer].append(pts)
T=[(e.dxf.layer,e.dxf.insert.x,e.dxf.insert.y,e.dxf.text) for e in msp.query('TEXT')]
pickle.dump(dict(H=dict(H),P=dict(P),I=dict(I),L=dict(L),T=T),open('in/geom.pkl','wb'))
for k,v in sorted(H.items()): print('H',k,len(v),round(sum(g.area for g in v)/1e4,2))
