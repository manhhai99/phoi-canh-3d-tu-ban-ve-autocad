import pyarrow.parquet as pq,pyproj,json,pickle,numpy as np,cv2
from shapely import wkb
from shapely.geometry import Polygon
from shapely.ops import transform,unary_union
md='/home/user/phoi-canh-3d-tu-ban-ve-autocad/du-an/phoi-canh-vung-kcn/'
D=json.load(open(md+'model.json'))
vn=pyproj.CRS.from_proj4("+proj=tmerc +lat_0=0 +lon_0=107 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +towgs84=-191.90441429,-39.30318279,-111.45032835,-0.00928836,0.01975479,-0.00427372,0.252906278 +units=m +no_defs")
tr=pyproj.Transformer.from_crs("EPSG:4326",vn,always_xy=True)
f=lambda x,y,z=None:(np.asarray(tr.transform(x,y)[0])-411180,np.asarray(tr.transform(x,y)[1])-2336910)
RG={}
for R in D['ranh']:
    p=Polygon(np.array(R['r']).reshape(-1,2)).buffer(0);RG[R['g']]=unary_union([RG[R['g']],p]) if R['g'] in RG else p
t=pq.read_table('bld.parquet').to_pylist()
out=[]
for r in t:
    g=wkb.loads(r['geometry'])
    if g.area<4e-8:continue   # ~ <500 m2
    g=transform(f,g)
    if g.area<500:continue
    for k in (4,6,7,5,1,2):
        if RG[k].buffer(20).contains(g.centroid):
            out.append(dict(g=k,geom=g,h=r['height'],nf=r['num_floors'],src=r['src'],cls=r['class']));break
pickle.dump(out,open('fp.pkl','wb'))
import collections;print(collections.Counter((o['g'],o['src']) for o in out))
