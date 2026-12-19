import pickle
from PIL import Image,ImageDraw
from shapely.geometry import Polygon
G=pickle.load(open('in/geom.pkl','rb'))
x0,x1,y0,y1=409900,412500,2335950,2337850; S=2.4
im=Image.new('RGB',(int((x1-x0)/S),int((y1-y0)/S)),'white'); d=ImageDraw.Draw(im)
def tr(p): return [((x-x0)/S,(y1-y)/S) for x,y in p]
ranh=G['P']['V_Ranh gioi QH'][0]
for lay,c in [('HTKT_GT_Longduong',(255,200,120)),('HTKT_GT_CHI GIOI XAY DUNG',(120,120,255)),('Dgbetong',(0,0,0)),('Dgnhua',(0,150,0)),('QH_DAT_Cayxanhchuyendung',(0,200,0))]:
    for g in G['P'].get(lay,[]):
        if g.area<400000 and ranh.buffer(50).contains(g): d.polygon(tr(g.exterior.coords),outline=c, width=2)
d.line(tr(ranh.exterior.coords),fill=(255,0,0),width=2)
im.save('pdf/blocks.png')
print({lay:sum(1 for g in G['P'].get(lay,[]) if ranh.buffer(50).contains(g)) for lay in G['P']})
