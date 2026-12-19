import pickle,random
from PIL import Image,ImageDraw,ImageFont
G=pickle.load(open('in/geom.pkl','rb'))
x0,x1,y0,y1=409900,412500,2335950,2337850; S=2.4
im=Image.new('RGB',(int((x1-x0)/S),int((y1-y0)/S)),'white'); d=ImageDraw.Draw(im)
pal={}
random.seed(3)
def tr(p): return [((x-x0)/S,(y1-y)/S) for x,y in p]
leg=[]
for k,v in G['H'].items():
    c=tuple(random.randint(30,230) for _ in range(3)); leg.append((k,c))
    for g in v:
        for poly in getattr(g,'geoms',[g]):
            d.polygon(tr(poly.exterior.coords),fill=c)
for g in G['P'].get('00-CT-congtrinh',[]): d.polygon(tr(g.exterior.coords),outline=(0,0,0))
for g in G['P'].get('V_Ranh gioi QH',[]): d.line(tr(g.exterior.coords),fill=(255,0,0),width=3)
for i,(k,c) in enumerate(leg): d.rectangle((5,5+i*14,15,15+i*14),fill=c); d.text((20,5+i*14),k.encode('ascii','replace').decode(),fill=(0,0,0))
im.save('pdf/hatch.png')
