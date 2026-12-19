import pickle,json,math,random,collections
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.affinity import rotate
from shapely.prepared import prep
random.seed(21)
exec(open('build2.py').read().split("layers=[];bld=[]")[0].split("random.seed(11)")[1])  # reuse helpers/cls/D1,D2
OUT='/home/user/phoi-canh-kcn-que-vo/'
layers=[];bld=[];boxes=[];cars=[];trucks=[];T=[];cl=[];ranhs=[]
st=collections.Counter(); gfa=0.0
def R(v,n=1): return round(v,n)
def addL(g,kind,geom,h):
    for p in polys(geom.simplify(0.3)): layers.append(dict(g=g,k=kind,h=h,r=rings(p)))
class Frame:
    def __init__(s,ang,c): s.a=ang;s.c=c;s.ca=math.cos(math.radians(ang));s.sa=math.sin(math.radians(ang))
    def pt(s,x,y):
        dx,dy=x-s.c.x,y-s.c.y; return (s.c.x+dx*s.ca-dy*s.sa, s.c.y+dx*s.sa+dy*s.ca)
    def geom(s,g): return rotate(g,s.a,origin=s.c)
def addbox(g,F,t,cx,cy,L,W,h,extra=None,ang=0):
    x,y=F.pt(cx,cy); d=dict(g=g,t=t,c=[R(x),R(y)],a=R(F.a+ang,2),l=R(L),w=R(W),h=R(h))
    if extra: d.update(extra)
    boxes.append(d); return d
def treeline(g,ls,step,skip=None):
    n=int(ls.length//step)
    for i in range(n):
        q=ls.interpolate(i*step+step/2)
        if skip is not None and skip.contains(q): continue
        T.append((g,q.x,q.y,random.uniform(.8,1.15)))
def parking(g,F,x0,y0,x1,y1,horiz=True):
    # stalls 2.6 x 5.5, rows with 7m aisle, cars along x
    addL(g,'park',F.geom(box(x0,y0,x1,y1)),0.54)
    y=y0+1
    while y+5.5<=y1-0.5:
        x=x0+1
        while x+2.6<=x1-1:
            if random.random()<.72:
                px,py=F.pt(x+1.3,y+2.75); cars.append((g,R(px),R(py),R(F.a+90+(180 if random.random()<.5 else 0),1)))
            x+=2.6
        y+=5.5 if (int((y-y0)/5.5)%2==0) else 5.5+7
def fit(usable_p,cx,cy,L,W,tries=7):
    for i in range(tries):
        b=box(cx-L/2,cy-W/2,cx+L/2,cy+W/2)
        if usable_p.contains(b): return L,W
        L*=.9;W*=.93
    return None
ROOFS=['blue','white','grey','teal']
def plot_layout(g,F,pp,front_low,md):
    """pp: plot polygon in frame coords"""
    global gfa
    usable=pp.buffer(-8,join_style=2); 
    if usable.is_empty: return
    up=prep(usable)
    # perimeter belt
    belt=pp.difference(pp.buffer(-8,join_style=2))
    addL(g,'belt',F.geom(belt),0.56)
    inner=pp.buffer(-4,join_style=2)
    if inner.geom_type=='Polygon':
        treeline(g,F.geom(inner.exterior),7.5)
    x0,y0,x1,y1=usable.bounds
    W=x1-x0; D=y1-y0
    s=1 if front_low else -1
    yf=y0 if front_low else y1      # front edge
    yb=y1 if front_low else y0
    # --- front zone: guard, office, canteen, parking
    gx=x0+W*random.choice([.3,.5,.7])
    addbox(g,F,'guard',gx,yf+s*6,10,6,3.6); 
    ow=random.choice([45,54,60]); od=18; ofl=random.choice([3,4,4,5])
    ox=x0+ow/2+6
    addbox(g,F,'office',ox,yf+s*(14+od/2),ow,od,ofl*3.6); gfa+=ow*od*ofl; st['office']+=1
    pk_x0=ox+ow/2+10; pk_x1=min(x1-6,pk_x0+random.choice([45,60,75]))
    if pk_x1-pk_x0>20:
        ya,yb2=sorted((yf+s*12,yf+s*44))
        parking(g,F,pk_x0,ya,pk_x1,yb2)
    if W>170:
        cw=random.choice([30,36]); addbox(g,F,'canteen',x1-cw/2-6,yf+s*28,cw,20,2*4.2); gfa+=cw*20*2
    # --- factory zone
    fz0=yf+s*62; fz1=yb-s*30
    zy0,zy1=sorted((fz0,fz1)); zd=zy1-zy0; zw=W-24
    if zd<40 or zw<40: return
    typ=random.choices(['gable','multi'],[0.6,0.4])[0]
    nrow=2 if zd>270 else 1
    rowd=(zd-20*(nrow-1))/nrow
    facs=[]
    for r in range(nrow):
        cy=zy0+rowd/2+r*(rowd+20)
        if typ=='gable':
            ncol=1 if zw<330 else 2
            L=(zw-24*(ncol-1))/ncol*random.uniform(.82,.98)
            Wd=min(rowd*random.uniform(.78,.95),180)
            for k in range(ncol):
                cx=x0+12+L/2+k*(L+20) if ncol>1 else (x0+x1)/2
                f=fit(usable,cx,cy,L,Wd)
                if not f: continue
                L2,W2=f; L2=round(L2/6)*6; W2=round(W2/6)*6
                eave=random.choice([10,11,12,13.5]); rise=W2/2*math.tan(math.radians(random.choice([6,8,10])))
                facs.append((cx,cy,L2,W2)); addbox(g,F,'gable',cx,cy,L2,W2,eave,dict(r=R(rise,2),rc=random.choice(ROOFS)))
                gfa+=L2*W2; st['gable']+=1
        else:
            L=min(zw*.92,random.choice([144,168,192,216]))
            Wd=min(rowd*.9,random.choice([72,84,96,108]))
            ncol=max(1,int((zw+20)//(L+24)))
            ncol=min(ncol,3)
            span=ncol*L+(ncol-1)*24; sx=(x0+x1)/2-span/2+L/2
            for k in range(ncol):
                cx=sx+k*(L+24)
                f=fit(usable,cx,cy,L,Wd)
                if not f: continue
                L2,W2=f; fl=random.choice([4,5,6,7,7,7])
                facs.append((cx,cy,L2,W2)); addbox(g,F,'multi',cx,cy,L2,W2,fl*4.5,dict(fl=fl,rc=random.choice(['white','grey'])))
                gfa+=L2*W2*fl; st['multi']+=1
    if not facs:
        c=usable.centroid; bx0,by0,bx1,by1=usable.bounds
        f=fit(usable,c.x,c.y,(bx1-bx0)*.6,(by1-by0)*.5,10)
        if f:
            L2,W2=f; facs.append((c.x,c.y,L2,W2)); addbox(g,F,'gable',c.x,c.y,L2,W2,11,dict(r=R(W2/2*0.12,2),rc=random.choice(ROOFS))); gfa+=L2*W2; st['gable']+=1
    # paved areas: apron around factories, front zone, back strip
    pav=[box(x0,min(yf,yf+s*58),x1,max(yf,yf+s*58)),box(x0,min(yb,yb-s*28),x1,max(yb,yb-s*28))]
    for cx,cy,L2,W2 in facs: pav.append(box(cx-L2/2,cy-W2/2,cx+L2/2,cy+W2/2).buffer(16,join_style=2))
    addL(g,'yard',F.geom(unary_union(pav).intersection(usable)),0.53)
    # factory green ring + trucks at back side
    tpos=[]
    for cx,cy,L2,W2 in facs:
        fb=box(cx-L2/2,cy-W2/2,cx+L2/2,cy+W2/2)
        ring=fb.buffer(6,join_style=2).difference(fb.buffer(0.5,join_style=2))
        # trucks: on back side
        by=cy+s*(W2/2)  # side towards back
        nt=random.randint(2,5)
        for i in range(nt):
            tx=cx-L2/2+20+i*(min(18,(L2-40)/max(nt,1)))
            ty=by+s*7.5
            px,py=F.pt(tx,ty); trucks.append((g,R(px),R(py),R(F.a+90,1)))
            tpos.append(box(tx-4,min(by,ty+s*9)-1,tx+4,max(by,ty+s*9)+1))
        dock=box(cx-L2/2,min(by,by+s*18),cx+L2/2,max(by,by+s*18))
        ring=ring.difference(dock)
        addL(g,'grass',F.geom(ring),0.57)
        rl=fb.buffer(3.5,join_style=2).exterior
        treeline(g,F.geom(rl),9,skip=F.geom(dock.buffer(2)))
    # back utilities: substation, tank, small warehouse
    ybk=yb-s*15
    if random.random()<.8: addbox(g,F,'sub',x1-14,ybk,12,8,4)
    addbox(g,F,'tank',x1-34,ybk,12,12,random.choice([8,10,12]))
    if W>200 and random.random()<.7:
        addbox(g,F,'wh',x0+40,ybk,60,24,7,dict(r=2.0,rc=random.choice(ROOFS))); gfa+=60*24
for g,D in ((1,D1),(2,D2)):
    C=cls[g]
    ranh=unary_union([p for k in C['ranh'] for p in D['P'].get(k,[])])
    ranh=unary_union([p for p in polys(ranh) if p.area>50000])
    for p in polys(ranh): ranhs.append(dict(g=g,r=rings(p)[0]))
    ind=U(D,C['ind']); svc=U(D,C['svc']); green=U(D,C['green']); water=U(D,C['water']); util=U(D,C['util'])
    lots_all=unary_union([ind,svc,util])
    addL(g,'road',ranh.union(lots_all).buffer(0),0.35)
    addL(g,'util',util,0.5); addL(g,'water',water.difference(lots_all),0.42); addL(g,'belt',green.difference(lots_all),0.55)
    for lot in polys(ind):
        if lot.area<5000: continue
        P=lotparams(D,lot,'ind')
        addL(g,'grass',lot,0.5)
        ang=axis(lot); c=lot.centroid; F=Frame(ang,c)
        lr=rotate(lot,-ang,origin=c); x0,y0,x1,y1=lr.bounds
        depth=y1-y0; rows=[(y0,y1,True)] if depth<=400 else [(y0,(y0+y1)/2,True),((y0+y1)/2,y1,False)]
        for ya,yb,fl in rows:
            xs=[x0]; 
            while x1-xs[-1]>0:
                w=random.choice([150,180,210,240,270,300])
                if x1-(xs[-1]+w)<130: xs.append(x1); break
                xs.append(xs[-1]+w)
            for i in range(len(xs)-1):
                pp=lr.intersection(box(xs[i],ya,xs[i+1],yb))
                pp=max(polys(pp),key=lambda q:q.area,default=None)
                if pp is None or pp.area<9000:
                    if pp is not None: addL(g,'grass',F.geom(pp),0.56)
                    continue
                st['plot']+=1
                plot_layout(g,F,pp,fl,P['md'])
    for lot in polys(svc):
        if lot.area<3000: continue
        P=lotparams(D,lot,'svc')
        addL(g,'plaza',lot,0.5)
        edge=lot.difference(lot.buffer(-8)); addL(g,'grass',edge,0.56)
        inner=lot.buffer(-4)
        if inner.geom_type=='Polygon': treeline(g,inner.exterior,7.5)
        pod=lot.buffer(-14,join_style=2)
        while pod.area>P['md']*lot.area*0.9 and not pod.is_empty: pod=pod.buffer(-2,join_style=2)
        for q in polys(pod):
            bld.append(dict(g=g,t='pod',h=round(3*4.2,1),r=rings(q.simplify(0.5)))); gfa+=q.area*3
            ang=axis(q); c=q.centroid; F=Frame(ang,c)
            for b in pack(q.buffer(-5),24,54,34):
                bc=b.centroid; rb=rotate(bc,-ang,origin=c)
                addbox(g,F,'tower',rb.x,rb.y,54,24,P['tctd']*3.6); gfa+=54*24*(P['tctd']-3); st['tower']+=1
        # parking ring between lot edge and podium
        sp=lot.buffer(-9).difference(pod.buffer(6))
        for q in polys(sp):
            if q.area>1500:
                addL(g,'park',q,0.54)
                cpp=prep(q.buffer(-2)); x0,y0,x1,y1=q.bounds; y=y0
                while y<y1:
                    x=x0
                    while x<x1:
                        if cpp.contains(Point(x,y)) and random.random()<.35: cars.append((g,R(x),R(y),R(random.choice([0,90,180,270]),0)))
                        x+=2.7
                    y+=6.2
    # green scatter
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
                if sg.geom_type=='LineString' and sg.length>20: cl.append([R(v) for x,y in sg.coords for v in (x,y)])
old=json.load(open(OUT+'model.json'))
data=dict(origin=old['origin'],crs=old['crs'],sat=old['sat'],layers=layers,bld=bld,boxes=boxes,
  cars=[v for c in cars for v in c[1:]],trucks=[v for c in trucks for v in c[1:]],
  trees=[[R(v) for t in T if t[0]==g for v in (t[1],t[2])] for g in (1,2)],tscale=[[R(t[3],2) for t in T if t[0]==g] for g in (1,2)],
  cl=cl,ranh=ranhs,stats=dict(plot=st['plot'],fac=st['gable']+st['multi'],gable=st['gable'],multi=st['multi'],tower=st['tower'],gfa=R(gfa/1e4)))
json.dump(data,open(OUT+'model.json','w'),separators=(',',':'))
print(st,len(cars),len(trucks),len(T),data['stats'])
import os; print(os.path.getsize(OUT+'model.json'))
