import pickle,json,math,random
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from shapely.prepared import prep
random.seed(11)
D1,D2=pickle.load(open('in/sdd.pkl','rb'))
OUT='/home/user/phoi-canh-kcn-que-vo/'
old=json.load(open(OUT+'model.json'))
def polys(g):
    g=g.buffer(0); return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>4]
def rings(p): return [[round(v,1) for x,y in p.exterior.coords[:-1] for v in (x,y)]]+[[round(v,1) for x,y in h.coords[:-1] for v in (x,y)] for h in p.interiors]
U=lambda D,ks: unary_union([g for k in ks for g in D['H'].get(k,[])])
cls={1:dict(ind=['T_NHA MAY'],svc=['Dat dich vụ'],green=['BO','V_QHPK_QHDD_ CX Chuyen dung','CXCC'],water=['V_QHPK_QHDD_ Nuoc Song-Kenh-Muong'],
            util=['H-HTKT','H-bai xe','HT_DAT_Ditich_tongiao','q-O do thi ht','DAT_DD_Ohientrang'],ranh=['0-Ranh QH']),
     2:dict(ind=['HT- DAT CN HIEN TRANG'],svc=['Dat dich vụ'],green=['CXCl','cxtt'],water=['HL12'],
            util=['QHCT Bai Xe','QHDH_DAT_HTKT_Hatangkhac','V_QHPK_QHDD_ An ninh','NHA','@-Nghia trang HTr','Duong cong vu','HT_DAT_Ditich_tongiao','QHDH_DAT_HTXH_Truonghoc'],ranh=['V_Ranh gioi QH'])}
def num(s,d):
    try: return float(str(s).replace(',','.'))
    except: return d
def lotparams(D,lot,kind):
    best=None
    for lb in D['LB']:
        if lot.contains(Point(lb['xy'])): best=lb; break
    if best is None:
        for lb in D['LB']:
            if (kind=='svc')==lb.get('Name','').upper().startswith('HCDV') and num(lb.get('TCTD'),0)>=7:
                best=lb; break
    return dict(name=best.get('Name','') if best else '',tctd=int(num(best.get('TCTD'),7)) if best else 7,md=num(best.get('MD'),70)/100 if best else .7)
def axis(p):
    r=p.minimum_rotated_rectangle; c=list(r.exterior.coords)
    e=[(c[i],c[i+1]) for i in range(2)]; a,b=max(e,key=lambda s:math.dist(*s))
    return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def pack(area,W,L,gap,maxcov=None,lotA=None):
    ang=axis(area); c=area.centroid
    pr=rotate(area,-ang,origin=c); pp=prep(pr)
    x0,y0,x1,y1=pr.bounds; sx,sy=L+gap,W+gap; best=[]
    for fx in (0,.25,.5,.75):
        for fy in (0,.25,.5,.75):
            got=[]; y=y0+fy*sy
            while y+W<=y1:
                x=x0+fx*sx
                while x+L<=x1:
                    b=box(x,y,x+L,y+W)
                    if pp.contains(b): got.append(b)
                    x+=sx
                y+=sy
            if len(got)>len(best): best=got
    out=[rotate(b,ang,origin=c) for b in best]
    if maxcov and lotA:
        while out and sum(b.area for b in out)>maxcov*lotA: out.pop()
    return out
layers=[];bld=[];T=[];cl=[];ranhs=[];stats=dict(ind=0,svc=0,floor=0)
for g,D in ((1,D1),(2,D2)):
    C=cls[g]
    ranh=unary_union([p for k in C['ranh'] for p in D['P'].get(k,[])])
    ranh=unary_union([p for p in polys(ranh) if p.area>50000])
    for p in polys(ranh): ranhs.append(dict(g=g,r=rings(p)[0]))
    ind=U(D,C['ind']); svc=U(D,C['svc']); green=U(D,C['green']); water=U(D,C['water']); util=U(D,C['util'])
    lots_all=unary_union([ind,svc,util])
    def add(kind,geom,h):
        for p in polys(geom.simplify(0.3)): layers.append(dict(g=g,k=kind,h=h,r=rings(p)))
    add('road',ranh.union(lots_all).buffer(0),0.35)
    add('util',util,0.5); add('water',water.difference(lots_all),0.42); add('belt',green.difference(lots_all),0.55)
    for kind,geom in (('ind',ind),('svc',svc)):
        for lot in polys(geom):
            if lot.area<3000: continue
            P=lotparams(D,lot,kind)
            add('yard' if kind=='ind' else 'plaza',lot,0.5)
            edge=lot.difference(lot.buffer(-6)); add('grass',edge,0.56)
            if kind=='ind':
                ms=pack(lot.buffer(-10),60,110,20,P['md'],lot.area)
                if not ms: ms=pack(lot.buffer(-8),40,64,14,P['md'],lot.area)
                fh=4.5
                for b in ms:
                    bld.append(dict(g=g,t='ind',h=round(P['tctd']*fh,1),f=fh,r=rings(b)))
                    stats['ind']+=1; stats['floor']+=b.area*P['tctd']
            else:
                pod=lot.buffer(-12,join_style=2)
                while pod.area>P['md']*lot.area*0.95 and not pod.is_empty: pod=pod.buffer(-2,join_style=2)
                for q in polys(pod):
                    bld.append(dict(g=g,t='pod',h=round(3*4.2,1),f=4.2,r=rings(q.simplify(0.5))))
                    stats['floor']+=q.area*3
                    tw=pack(q.buffer(-5),24,54,34)
                    for b in tw:
                        bld.append(dict(g=g,t='svc',h=round(P['tctd']*3.6,1),f=3.6,r=rings(b)))
                        stats['svc']+=1; stats['floor']+=b.area*(P['tctd']-3)
            # perimeter trees
            ring_=lot.buffer(-3).exterior if lot.buffer(-3).geom_type=='Polygon' else None
            if ring_:
                n=int(ring_.length//10)
                for i in range(n):
                    q=ring_.interpolate(i*10); T.append((g,q.x,q.y,random.uniform(.85,1.1)))
    # trees in green
    def scatter(geom,step,jit):
        for p in polys(geom):
            pp=prep(p.buffer(-1.5)); x0,y0,x1,y1=p.bounds; y=y0
            while y<y1:
                x=x0+random.uniform(0,step)
                while x<x1:
                    px,py=x+random.uniform(-jit,jit),y+random.uniform(-jit,jit)
                    if pp.contains(Point(px,py)): T.append((g,px,py,random.uniform(.75,1.25)))
                    x+=step
                y+=step*.87
    scatter(green.difference(lots_all),7,2)
    for k in ('HTKT_GT_Timduong','V_GT_Tim duong'):
        for pts in D['L'].get(k,[]):
            ls=LineString(pts).intersection(ranh.buffer(-1))
            for sg in getattr(ls,'geoms',[ls]):
                if sg.geom_type=='LineString' and sg.length>20: cl.append([round(v,1) for x,y in sg.coords for v in (x,y)])
data=dict(origin=old['origin'],crs=old['crs'],sat=old['sat'],layers=layers,bld=bld,
          trees=[[round(v,1) for t in T if t[0]==g for v in (t[1],t[2])]+[] for g in (1,2)],
          tscale=[[round(t[3],2) for t in T if t[0]==g] for g in (1,2)],cl=cl,ranh=ranhs,
          stats=dict(ind=stats['ind'],svc=stats['svc'],gfa=round(stats['floor']/1e4,1)))
json.dump(data,open(OUT+'model.json','w'),separators=(',',':'))
import collections
print(collections.Counter((b['g'],b['t']) for b in bld), len(T), data['stats'])
for g,D in ((1,D1),(2,D2)):
    for lot in polys(U(D,cls[g]['ind'])):
        if lot.area>3000: print(g,lotparams(D,lot,'ind'),round(lot.area/1e4,2))
