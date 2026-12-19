import ezdxf,collections
from shapely.geometry import Polygon
doc=ezdxf.readfile('in/ktcq.dxf'); msp=doc.modelspace()
hc=collections.defaultdict(lambda:[0,0.0,collections.Counter()])
for h in msp.query('HATCH'):
    a=0
    for path in h.paths:
        try:
            if hasattr(path,'vertices'): pts=[(v[0],v[1]) for v in path.vertices]
            else:
                pts=[]
                for e in path.edges:
                    if e.type.name=='LINE' or e.EDGE_TYPE=='LineEdge': pts.append((e.start[0],e.start[1]))
            if len(pts)>2: a+=Polygon(pts).buffer(0).area
        except Exception as ex: pass
    k=h.dxf.layer; hc[k][0]+=1; hc[k][1]+=a
    col=h.dxf.get('true_color') ; hc[k][2][(h.dxf.pattern_name, h.dxf.color, col)]+=1
for k,v in sorted(hc.items(),key=lambda kv:-kv[1][1]): print(k,v[0],round(v[1]/1e4,2),'ha',v[2].most_common(3))
print()
ic=collections.Counter((e.dxf.layer,e.dxf.name) for e in msp.query('INSERT'))
for k,v in ic.most_common(40): print(v,k)
print([ (l.dxf.name,l.dxf.color) for l in doc.layers if l.dxf.name in ('00-CT-congtrinh','QH_DAT_Cayxanhchuyendung','HTKT_GT_Longduong','0_LONG_DUONG','landscape','cong trinh','00-BoLo','CXCl')])
