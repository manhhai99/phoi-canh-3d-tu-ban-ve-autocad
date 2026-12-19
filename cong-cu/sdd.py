import ezdxf,pickle,collections
from ezdxf import path as zpath
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from pyproj import Transformer
OX,OY=411180.0,2336910.0
tr1=Transformer.from_crs("+proj=tmerc +lat_0=0 +lon_0=105.5 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m +no_defs",
                         "+proj=tmerc +lat_0=0 +lon_0=107 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m +no_defs",always_xy=True)
def mk(f,zone1):
    doc=ezdxf.readfile(f); msp=doc.modelspace()
    def T(x,y):
        if zone1: x,y=tr1.transform(x,y)
        return (x-OX,y-OY)
    H=collections.defaultdict(list); P=collections.defaultdict(list); L=collections.defaultdict(list); LB=[]
    for h in msp.query('HATCH'):
        try: ps=zpath.from_hatch(h)
        except Exception: continue
        rings=[]
        for p in ps:
            pts=[T(v.x,v.y) for v in p.flattening(0.3)]
            if len(pts)>2: rings.append(Polygon(pts).buffer(0))
        # even-odd: biggest minus others contained
        rings.sort(key=lambda g:-g.area)
        g=None
        for r in rings:
            if g is None: g=r
            elif g.contains(r.representative_point()): g=g.difference(r)
            else: g=g.union(r)
        if g is not None and g.area>1: H[h.dxf.layer].append(g)
    for e in msp.query('LWPOLYLINE LINE ARC'):
        try: pts=[T(v.x,v.y) for v in zpath.make_path(e).flattening(0.4)]
        except Exception: continue
        if len(pts)<2: continue
        if e.dxftype()=='LWPOLYLINE' and e.closed and len(pts)>2: P[e.dxf.layer].append(Polygon(pts).buffer(0))
        L[e.dxf.layer].append(pts)
    for e in msp.query('INSERT'):
        if e.dxf.layer in ('L-Kyhieu','l kihieu dv'):
            a={t.dxf.tag:t.dxf.text for t in e.attribs}
            LB.append(dict(xy=T(e.dxf.insert.x,e.dxf.insert.y),**a))
    return dict(H=dict(H),P=dict(P),L=dict(L),LB=LB)
D1=mk('in/sdd1.dxf',True); D2=mk('in/sdd2.dxf',False)
pickle.dump((D1,D2),open('in/sdd.pkl','wb'))
for n,D in (('GD1',D1),('GD2',D2)):
    print(n)
    for k,v in D['H'].items(): print('  H',k,len(v),round(sum(g.area for g in v)/1e4,2))
    for k in ('0-Ranh QH','V_Ranh gioi QH'):
        for g in D['P'].get(k,[]): print('  ranh',k,round(g.area/1e4,2),[round(c) for c in g.bounds])
