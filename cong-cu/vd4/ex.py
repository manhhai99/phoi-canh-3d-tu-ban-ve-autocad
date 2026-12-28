import ezdxf,numpy as np,pyproj,pickle,collections
from ezdxf import path as ezp
d=ezdxf.readfile('/root/.claude/uploads/4920ed6d-136b-5cff-a7d1-c7cd0166bd03/8e8d2fbc-VD4.dxf');m=d.modelspace()
f=lambda l:pyproj.CRS.from_proj4(f"+proj=tmerc +lat_0=0 +lon_0={l} +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +units=m")
T=pyproj.Transformer.from_crs(f(105),f(107),always_xy=True)
def tr(P):
    P=np.asarray(P,float);x,y=T.transform(P[:,0],P[:,1]);return np.c_[x-411180,y-2336910]
G=collections.defaultdict(list);Z=collections.Counter()
for e in m:
    t=e.dxftype()
    if t in('LWPOLYLINE','LINE','ARC','ELLIPSE','SPLINE','POLYLINE','HATCH','CIRCLE'):
        try:
            if t=='HATCH':
                for p in e.paths.rendering_paths(e.dxf.elevation) if False else []:pass
                ps=[ezp.from_hatch_boundary_path(b,ocs=e.ocs(),elevation=e.dxf.elevation.z) for b in e.paths]
            else: ps=[ezp.make_path(e)]
            for p in ps:
                v=np.array([(q.x,q.y) for q in p.flattening(0.3)])
                if len(v)>1:G[(e.dxf.layer,t)].append(tr(v))
            if t=='LWPOLYLINE':Z[round(e.dxf.elevation,1)]+=1
        except Exception as ex:pass
pickle.dump(dict(G),open('vd4.pkl','wb'))
for k,v in G.items():
    a=np.vstack(v);print(k,len(v),a.min(0).round(),a.max(0).round())
print(Z.most_common(10))
