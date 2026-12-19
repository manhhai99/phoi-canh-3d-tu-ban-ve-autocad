import pickle,json,math,random,sys
sys.path.insert(0,'.')
from geo import *
import geo as GEO
from shapely.geometry import Polygon,Point,LineString,MultiPolygon
from shapely.ops import unary_union
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
OUT='/home/user/phoi-canh-kcn-que-vo/'
G=pickle.load(open('in/geom.pkl','rb'))
parts=pickle.load(open('in/parts.pkl','rb'))
OX,OY=411180.0,2336910.0
ranh=G['P']['V_Ranh gioi QH'][0]
def ring(g): return [round(v,1) for x,y in g.exterior.coords[:-1] for v in (x-OX,y-OY)]
def rings(g):
    r=[ring(g)]+[[round(v,1) for x,y in h.coords[:-1] for v in (x-OX,y-OY)] for h in g.interiors]
    return r
def polys(g):
    g=g.buffer(0)
    return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>4]
L=[]
def add(kind,g,h,simp=0.3):
    for p in polys(g.simplify(simp)):
        L.append(dict(k=kind,h=h,r=rings(p)))
add('road',ranh,0.35)
blocks=unary_union([g for g,w in parts if g.area>8000])
add('yard',blocks,0.5)
green=unary_union(G['H'].get('landscape',[])+G['H'].get('V_QHPK_QHDD_ CX Chuyen dung',[])+G['H'].get('cxtt',[])).intersection(ranh.buffer(5))
add('grass',green,0.62)
belt=unary_union(G['H'].get('CXCl',[])+G['H'].get('CXCC',[])+G['H'].get('BO',[])).intersection(ranh.buffer(80))
add('belt',belt,0.6)
water=unary_union(G['H'].get('HL12',[])+G['H'].get('HACTH SONG HO',[])).intersection(ranh.buffer(5))
add('water',water,0.45)
util=unary_union(G['H'].get('00-BoLo',[])).intersection(ranh)
add('util',util,0.56)
park=unary_union(G['H'].get('H-bai xe',[])+G['H'].get('V_QHPK_QHDD_ Dat Bai do xe',[])+G['H'].get('Dat dich vụ',[]))
# buildings
B=[]
bh=unary_union(G['H'].get('cong trinh',[]))
bpolys=polys(bh)
for p in bpolys:
    a=p.area
    h=14 if a>8000 else 11 if a>2500 else 8 if a>600 else 5
    B.append(dict(h=h,r=rings(p.simplify(0.2))))
others=[g for g in G['P'].get('00-CT-congtrinh',[]) if 12<g.area<2500 and ranh.contains(g) and g.intersection(bh).area<0.2*g.area]
others=polys(unary_union(others))
for p in others:
    a=p.area
    B.append(dict(h=4 if a<100 else 7,r=rings(p.simplify(0.2))))
print('buildings',len(bpolys),len(others))
# trees
random.seed(7)
T=[]
for (lay,name),pts in G['I'].items():
    if lay in ('datcx','THUC VAT','san vuon','!O goc cay'):
        for x,y,r,s in pts:
            if ranh.buffer(60).contains(Point(x,y)): T.append((x,y,random.uniform(0.8,1.2)))
def scatter(g,step,jit):
    if g.is_empty: return
    x0,y0,x1,y1=g.bounds
    pg=g.buffer(-1.5)
    from shapely.prepared import prep
    pp=prep(pg)
    y=y0
    while y<y1:
        x=x0+random.uniform(0,step)
        while x<x1:
            px,py=x+random.uniform(-jit,jit),y+random.uniform(-jit,jit)
            if pp.contains(Point(px,py)): T.append((px,py,random.uniform(0.7,1.25)))
            x+=step
        y+=step*0.87
scatter(belt,6.5,2.0)
scatter(green.difference(water.buffer(3)),14,5)
# street trees along block edges
bset=[p for p in polys(blocks)]
for p in bset:
    e=p.buffer(-2.5).exterior if not p.buffer(-2.5).is_empty and p.buffer(-2.5).geom_type=='Polygon' else None
    if e is None: continue
    n=int(e.length//11)
    for i in range(n):
        q=e.interpolate(i*11)
        if not bh.buffer(3).contains(q): T.append((q.x,q.y,random.uniform(0.85,1.1)))
print('trees',len(T))
trees=[round(v,1) if i%3<2 else round(v,2) for t in T for i,v in enumerate((t[0]-OX,t[1]-OY,t[2]))]
# centerlines
C=[]
for lay in ('HTKT_GT_Timduong','V_GT_Tim duong'):
    for p in G['L'].get(lay,[]):
        ls=LineString(p).intersection(ranh.buffer(-1))
        for sg in getattr(ls,'geoms',[ls]):
            if sg.geom_type=="LineString" and sg.length>20: C.append([round(v,1) for x,y in sg.coords for v in (x-OX,y-OY)])
# context roads outside (edges)
# satellite plane corners (image pixel corners -> dxf)
import numpy as np
def img2dxf(c,r):
    u=9.0+c/IW*2053.4286; v=9.0+r/IH*3351.72
    y=(u-GEO.X0-GEO.dx)*GEO.s+GEO.cy; x=(v-GEO.Y0-GEO.dy)*GEO.s+GEO.cx
    return x,y
corn=[img2dxf(0,0),img2dxf(IW,0),img2dxf(IW,IH),img2dxf(0,IH)]
for c in [(0,0),(IW,IH)]:
    a=img2dxf(*c); print('chk',c,[round(q,1) for q in dxf2img(*a)])
sat=[[round(x-OX,1),round(y-OY,1)] for x,y in corn]
ranhR=ring(ranh)
data=dict(origin=[OX,OY],crs='VN-2000 / TM-3 107°00′',sat=sat,layers=L,bld=B,trees=trees,cl=C,ranh=ranhR)
pass
print('sat',sat)
# ---- GĐ1 from PDF hatch masks (already in local coords)
g1=pickle.load(open('in/gd1poly.pkl','rb'))
def rings0(p): return [[round(v,1) for x,y in p.exterior.coords[:-1] for v in (x,y)]]+[[round(v,1) for x,y in h.coords[:-1] for v in (x,y)] for h in p.interiors]
L1=[];B1=[];T1=[]
for p in g1['green']:
    for q in polys(p.simplify(0.8)): L1.append(dict(k='grass',h=0.5,r=rings0(q)))
for p in g1['teal']:
    for q in polys(p.simplify(0.8)): L1.append(dict(k='belt',h=0.45,r=rings0(q)))
for p in g1['blue']:
    for q in polys(p.simplify(0.8)):
        a=q.area; h=14 if a>8000 else 11 if a>2500 else 8 if a>600 else 5
        B1.append(dict(h=h,r=rings0(q)))
T=[]
belt1=unary_union(g1['teal'])
scatter(belt1,7,2.0)
bl1=unary_union(g1['blue']).buffer(4)
for p in g1['green']:
    if p.area>3000:
        e=p.buffer(-2.0)
        if e.geom_type=='Polygon':
            ex=e.exterior; n=int(ex.length//12)
            for i in range(n):
                q=ex.interpolate(i*12)
                if not bl1.contains(q): T.append((q.x,q.y,random.uniform(0.8,1.1)))
data['gd1']=dict(layers=L1,bld=B1,trees=[round(v,1) if i%3<2 else round(v,2) for t in T for i,v in enumerate(t)])
print('gd1',len(L1),len(B1),len(T))
pass
# average edge colour of satellite
im=Image.open(OUT+'sat.jpg').convert('RGB'); a=np.asarray(im).astype(float)
edge=np.concatenate([a[:40].reshape(-1,3),a[-40:].reshape(-1,3),a[:,:40].reshape(-1,3),a[:,-40:].reshape(-1,3)])
print('edge colour #%02x%02x%02x'%tuple(int(v) for v in edge.mean(0)))
json.dump(data,open(OUT+'model.json','w'),separators=(',',':'))
