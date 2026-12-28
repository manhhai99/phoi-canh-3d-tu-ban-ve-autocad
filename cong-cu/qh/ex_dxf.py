# Trích xuất Drawing1: polygon sử dụng đất (hatch/lwpolyline), đường (line/arc/poly), block
import sys, pickle, math
from ezdxf import recover
from ezdxf.math import Matrix44
OX,OY=411180,2336910
doc,aud=recover.readfile(sys.argv[1]); msp=doc.modelspace()
P=[];L=[];B=[]
def lw(e,m=None):
    pts=[]
    try:
        for x,y,*_ in e.get_points('xyb'):pts.append((x,y))
        if e.has_arc:  # xấp xỉ cung
            pts=[(v.x,v.y) for v in e.flattening(0.5)]
    except Exception: return None
    if m is not None: pts=[tuple(m.transform((x,y,0)))[:2] for x,y in pts]
    return [(x-OX,y-OY) for x,y in pts]
def hatch_paths(e,m=None):
    out=[]
    for p in e.paths:
        try:
            pts=[]
            if hasattr(p,'vertices'): pts=[(v[0],v[1]) for v in p.vertices]
            else:
                from ezdxf.path import from_hatch_edge_path
                pts=[(v.x,v.y) for v in from_hatch_edge_path(p).flattening(0.5)]
            if m is not None: pts=[tuple(m.transform((x,y,0)))[:2] for x,y in pts]
            if len(pts)>=3: out.append([(x-OX,y-OY) for x,y in pts])
        except Exception: pass
    return out
def walk(ents,m=None,lay=None,depth=0):
    for e in ents:
        t=e.dxftype(); l=e.dxf.layer if (lay is None or e.dxf.layer!='0') else lay
        if t=='HATCH':
            for pts in hatch_paths(e,m): P.append((l,'H',pts))
        elif t=='LWPOLYLINE':
            pts=lw(e,m)
            if pts and len(pts)>=2: (P if e.closed and len(pts)>=3 else L).append((l,'P',pts) if e.closed else (l,'L',pts))
        elif t in('LINE','ARC','ELLIPSE','SPLINE','CIRCLE'):
            try:
                if t=='LINE': pts=[(e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y)]
                else: pts=[(v.x,v.y) for v in e.flattening(0.5)]
                if m is not None: pts=[tuple(m.transform((x,y,0)))[:2] for x,y in pts]
                L.append((l,t,[(x-OX,y-OY) for x,y in pts]))
            except Exception: pass
        elif t=='INSERT' and depth<4:
            mm=e.matrix44(); mm=mm if m is None else mm@m
            B.append((l,e.dxf.name,(e.dxf.insert.x-OX,e.dxf.insert.y-OY)))
            try: walk(doc.blocks[e.dxf.name],mm,l,depth+1)
            except Exception: pass
walk(msp)
pickle.dump(dict(P=P,L=L,B=B),open(sys.argv[2],'wb'))
print(len(P),len(L),len(B))
