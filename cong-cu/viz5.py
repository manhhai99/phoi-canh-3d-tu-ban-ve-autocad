import pickle,random
from PIL import Image,ImageDraw
from shapely.geometry import Point
D1,D2=pickle.load(open('in/sdd.pkl','rb'))
x0,x1,y0,y1=-1600,1150,-750,1900; S=2.2
im=Image.new('RGB',(int((x1-x0)/S),int((y1-y0)/S)),'white'); d=ImageDraw.Draw(im)
def tr(p): return [((x-x0)/S,(y1-y)/S) for x,y in p]
random.seed(5); leg=[]
for n,D in (('1',D1),('2',D2)):
    for k,v in D['H'].items():
        c=tuple(random.randint(30,230) for _ in range(3)); leg.append((n+' '+k,c))
        for g in v:
            for p in getattr(g,'geoms',[g]): d.polygon(tr(p.exterior.coords),fill=c)
    for lb in D['LB']:
        x,y=lb['xy']; px,py=tr([(x,y)])[0]; d.ellipse((px-3,py-3,px+3,py+3),fill='black'); d.text((px+4,py-6),lb['Name'],fill='black')
for i,(k,c) in enumerate(leg): d.rectangle((5,5+i*13,14,14+i*13),fill=c); d.text((18,4+i*13),k.encode('ascii','replace').decode(),fill='black')
im.save('r/lu.png')
