import pickle,sys
sys.path.insert(0,'.')
import geo as GEO
from PIL import Image,ImageDraw
D1,D2=pickle.load(open('in/sdd.pkl','rb'))
im=Image.open('pdf/bg_r8.jpg'); dr=ImageDraw.Draw(im,'RGBA')
def P(x,y): u,v=GEO.dxf2img(x+411180,y+2336910); return (u/8,v/8)
col={'T_NHA MAY':(160,60,200,140),'HT- DAT CN HIEN TRANG':(160,60,200,140),'Dat dich vụ':(255,80,80,160)}
for D in (D1,D2):
    for k,c in col.items():
        for g in D['H'].get(k,[]):
            for p in getattr(g,'geoms',[g]): dr.polygon([P(*q) for q in p.exterior.coords],fill=c,outline=(255,255,0,255))
    for k in ('0-Ranh QH','V_Ranh gioi QH'):
        for g in D['P'].get(k,[]): dr.line([P(*q) for q in g.exterior.coords],fill=(255,0,0,255),width=3)
im=im.crop((0,700,2139,3200)).rotate(90,expand=True); im.thumbnail((1400,1400)); im.save('r/ov2.jpg',quality=85)
