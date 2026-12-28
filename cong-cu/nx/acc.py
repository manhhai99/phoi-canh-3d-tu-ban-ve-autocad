import pickle,json,cv2,numpy as np,sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
FP=pickle.load(open('fp.pkl','rb'));DT=pickle.load(open('det2.pkl','rb'))
REJ={0,16,2,3,8,9}   # det2 ids loại
acc=[]
osm=[o for o in FP if o['src']=='OpenStreetMap']
for o in osm:acc.append(dict(g=o['g'],geom=o['geom'].buffer(0),src='osm',h=o['h'],nf=o['nf']))
OU=unary_union([o['geom'] for o in osm]).buffer(2)
for o in FP:
    if o['src']=='OpenStreetMap' or o['g'] not in(4,6,7):continue
    g=o['geom'].buffer(0);r=g.minimum_rotated_rectangle;xy=np.array(r.exterior.coords)
    e=sorted([np.hypot(*(xy[1]-xy[0])),np.hypot(*(xy[2]-xy[1]))])
    if e[0]<14 or e[1]/e[0]>5 or g.area/r.area<0.75 or g.intersection(OU).area>0.2*g.area:continue
    acc.append(dict(g=o['g'],geom=g,src='gob',h=o['h'],nf=o['nf']))
for d in DT:
    if d['id'] in REJ:continue
    acc.append(dict(g=d['g'],geom=d['geom'],src='det',h=None,nf=None))
pickle.dump(acc,open('acc.pkl','wb'))
import collections;print(collections.Counter((a['g'],a['src']) for a in acc))
