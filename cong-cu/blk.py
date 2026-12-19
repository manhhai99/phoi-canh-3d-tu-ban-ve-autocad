import pickle
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union,polygonize
from PIL import Image,ImageDraw
import random
G=pickle.load(open('in/geom.pkl','rb'))
ranh=G['P']['V_Ranh gioi QH'][0]
lines=[LineString(p) for lay in ('HTKT_GT_Longduong',) for p in G['L'][lay] if len(p)>1]
lines=[l for l in lines if l.intersects(ranh.buffer(30))]
lines.append(ranh.exterior)
u=unary_union(lines)
faces=[f for f in polygonize(u) if f.area>500 and ranh.buffer(1).contains(f)]
print(len(faces), sorted(int(f.area) for f in faces)[-30:])
pickle.dump(faces,open('in/faces.pkl','wb'))
x0,x1,y0,y1=409900,412500,2335950,2337850; S=2.4
im=Image.new('RGB',(int((x1-x0)/S),int((y1-y0)/S)),'white'); d=ImageDraw.Draw(im)
def tr(p): return [((x-x0)/S,(y1-y)/S) for x,y in p]
random.seed(1)
for f in faces: d.polygon(tr(f.exterior.coords),fill=tuple(random.randint(80,250) for _ in range(3)),outline=(0,0,0))
for l in lines: d.line(tr(l.coords),fill=(0,0,0))
im.save('pdf/faces.png')
