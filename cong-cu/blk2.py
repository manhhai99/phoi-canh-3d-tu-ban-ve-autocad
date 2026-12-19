import pickle,random
from shapely.geometry import LineString
from shapely.ops import unary_union
from PIL import Image,ImageDraw
G=pickle.load(open('in/geom.pkl','rb'))
ranh=G['P']['V_Ranh gioi QH'][0]
lines=[LineString(p) for p in G['L']['HTKT_GT_Longduong'] if len(p)>1]
lines=[l for l in lines if l.intersects(ranh.buffer(30))]
u=unary_union([l.buffer(1.2,cap_style=2) for l in lines])
rest=ranh.difference(u)
parts=sorted(getattr(rest,'geoms',[rest]),key=lambda g:-g.area)
out=[]
for g in parts:
    w=2*g.area/max(g.length,1)
    out.append((g,w))
print(len(parts),[ (int(g.area),round(w,1)) for g,w in out[:40]])
pickle.dump(out,open('in/parts.pkl','wb'))
x0,x1,y0,y1=409900,412500,2335950,2337850; S=2.4
im=Image.new('RGB',(int((x1-x0)/S),int((y1-y0)/S)),'white'); d=ImageDraw.Draw(im)
def tr(p): return [((x-x0)/S,(y1-y)/S) for x,y in p]
random.seed(2)
for g,w in out:
    if g.area<50: continue
    c=(60,60,60) if w<12 else tuple(random.randint(120,250) for _ in range(3))
    d.polygon(tr(g.exterior.coords),fill=c)
im.save('pdf/parts.png')
