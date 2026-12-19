import pickle,math,json,random,numpy as np,collections
from shapely.geometry import Polygon,box
from shapely.affinity import rotate
from shapely.prepared import prep
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
exec(open('build2.py').read().split("layers=[];bld=[]")[0].split("random.seed(11)")[1])
EDGE={1:['V_GT_long duong','HTKT_GT_Longduong','V_GT PHAN CÁH'],2:['HTKT_GT_Longduong','V_GT_long duong']}
for g,D in ((1,D1),(2,D2)):
    C=cls[g]
    ranh=unary_union([p for p in polys(unary_union([p for k in C['ranh'] for p in D['P'].get(k,[])])) if p.area>50000])
    allh=unary_union([U(D,C[k]) for k in ('ind','svc','green','water','util')])
    cor=ranh.difference(allh)
    print('G',g,'corridor ha',round(cor.area/1e4,2))
    lines=[LineString(p) for k in EDGE[g] for p in D['L'].get(k,[]) if len(p)>1]
    tree=STRtree(lines)
    for k in ('HTKT_GT_Timduong','V_GT_Tim duong'):
        for pts in D['L'].get(k,[]):
            ls=LineString(pts).intersection(ranh.buffer(-1))
            for sg in getattr(ls,'geoms',[ls]):
                if sg.geom_type!='LineString' or sg.length<60: continue
                res=[]
                for d in np.arange(5,sg.length-5,15):
                    p=sg.interpolate(d);q=sg.interpolate(d+1);tx,ty=q.x-p.x,q.y-p.y;n=math.hypot(tx,ty);nx,ny=-ty/n,tx/n
                    ray=LineString([(p.x-45*nx,p.y-45*ny),(p.x+45*nx,p.y+45*ny)])
                    offs=[]
                    for i in tree.query(ray):
                        x=ray.intersection(lines[i])
                        for pt in getattr(x,'geoms',[x]):
                            if pt.geom_type=='Point': offs.append(round((pt.x-p.x)*nx+(pt.y-p.y)*ny,1))
                    xc=ray.intersection(cor.boundary)
                    ce=sorted(round((pt.x-p.x)*nx+(pt.y-p.y)*ny,1) for pt in getattr(xc,'geoms',[xc]) if pt.geom_type=='Point')
                    res.append((sorted(set(offs)),ce))
                print(k,round(sg.length),res[len(res)//2])
