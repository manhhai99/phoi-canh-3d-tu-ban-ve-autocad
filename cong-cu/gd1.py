import pickle,sys,collections
sys.path.insert(0,'.')
import geo as GEO
from shapely.geometry import Polygon
from shapely.ops import unary_union
d=pickle.load(open('pdf/draw.pkl','rb'))
def d2x(u,v): return ((v-GEO.Y0-GEO.dy)*GEO.s+GEO.cx-411180, (u-GEO.X0-GEO.dx)*GEO.s+GEO.cy-2336910)
G=pickle.load(open('in/geom.pkl','rb'))
ranh=G['P']['V_Ranh gioi QH'][0]
from shapely.affinity import translate
ranhL=translate(ranh,-411180,-2336910)
byc=collections.defaultdict(list)
for o in d:
    if o[1] and len(o[4])>=3:
        k=tuple(round(x,2) for x in o[1])
        p=Polygon([d2x(*q) for q in o[4]]).buffer(0)
        if p.area>1 and not ranhL.buffer(20).contains(p): byc[k].append(p)
for k,v in byc.items():
    u=unary_union(v); 
    print(k,len(v),round(u.area/1e4,2), u.bounds)
pickle.dump({k:unary_union(v) for k,v in byc.items()},open('in/pdffill.pkl','wb'))
