import json
import pickle,json,math,random,collections
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box,MultiPolygon
from shapely.ops import unary_union,nearest_points,polygonize
from shapely.affinity import rotate
from shapely.prepared import prep
from shapely.strtree import STRtree
random.seed(27)
exec(open('build2.py').read().split("layers=[];bld=[]")[0].split("random.seed(11)")[1])  # helpers, cls, D1,D2
OUT='/home/user/phoi-canh-kcn-que-vo/'
layers=[];bld=[];boxes=[];cars=[];trucks=[];buses=[];T=[];mk=[];ranhs=[];lights=[];fences=[];graves=[];wires=[];rails=[];decks=[];dcars=[];ramps=[];rpiers=[]
st=collections.Counter(); gfa=0.0
def R(v,n=1): return round(v,n)
def addL(g,kind,geom,h):
    for p in polys(geom.simplify(0.3)): layers.append(dict(g=g,k=kind,h=h,r=rings(p)))
class Frame:
    def __init__(s,ang,c): s.a=ang;s.c=c;s.ca=math.cos(math.radians(ang));s.sa=math.sin(math.radians(ang))
    def pt(s,x,y):
        dx,dy=x-s.c.x,y-s.c.y; return (s.c.x+dx*s.ca-dy*s.sa, s.c.y+dx*s.sa+dy*s.ca)
    def geom(s,g): return rotate(g,s.a,origin=s.c)
def frame_of(p):
    ang=axis(p); c=p.centroid; F=Frame(ang,c); return F,rotate(p,-ang,origin=c)
def addbox(g,F,t,cx,cy,L,W,h,extra=None,ang=0):
    x,y=F.pt(cx,cy); d=dict(g=g,t=t,c=[R(x),R(y)],a=R(F.a+ang,2),l=R(L),w=R(W),h=R(h))
    if extra: d.update(extra)
    boxes.append(d); return d
def tree(g,x,y,s=None): T.append((g,x,y,s if s else random.uniform(.8,1.15)))
def treeline(g,ls,step,skip=None,sc=None):
    n=int(ls.length//step)
    for i in range(n):
        q=ls.interpolate(i*step+step/2)
        if skip is not None and skip.contains(q): continue
        tree(g,q.x,q.y,sc)
def fence(geom,h=2.2):
    for p in polys(geom):
        fences.append([R(v) for x,y in p.exterior.coords for v in (x,y)]+[h])
def scatter(g,geom,step,jit,sc=(.75,1.25)):
    for p in polys(geom):
        pp=prep(p.buffer(-1.5)); x0,y0,x1,y1=p.bounds; y=y0
        while y<y1:
            x=x0+random.uniform(0,step)
            while x<x1:
                px,py=x+random.uniform(-jit,jit),y+random.uniform(-jit,jit)
                if pp.contains(Point(px,py)): tree(g,px,py,random.uniform(*sc))
                x+=step
            y+=step*.87
def parking(g,F,x0,y0,x1,y1,fill=.72):
    addL(g,'park',F.geom(box(x0,y0,x1,y1)),0.54)
    y=y0+1;k=0
    while y+5.5<=y1-0.5:
        x=x0+1
        while x+2.6<=x1-1:
            if random.random()<fill:
                px,py=F.pt(x+1.3,y+2.75); cars.append((g,R(px),R(py),R(F.a+90+(180 if random.random()<.5 else 0),1)))
            x+=2.6
        y+=5.5 if k%2==0 else 5.5+7; k+=1
def fit(usable_p,cx,cy,L,W,tries=7):
    for i in range(tries):
        b=box(cx-L/2,cy-W/2,cx+L/2,cy+W/2)
        if usable_p.contains(b): return L,W
        L*=.9;W*=.93
    return None
ROOFS=['blue','white','grey','teal']

# ------------------------------------------------------------------ factories (denser)
def plot_layout(g,F,pp,front_low,md):
    global gfa
    usable=pp.buffer(-6,join_style=2)
    if usable.is_empty: return
    belt=pp.difference(usable); addL(g,'belt',F.geom(belt),0.56)
    inner=pp.buffer(-3,join_style=2)
    if inner.geom_type=='Polygon': treeline(g,F.geom(inner.exterior),8)
    fence(F.geom(pp.buffer(-0.5,join_style=2)),2.0)
    x0,y0,x1,y1=usable.bounds; W=x1-x0
    s=1 if front_low else -1
    yf=y0 if front_low else y1; yb=y1 if front_low else y0
    gx=x0+W*random.choice([.3,.5,.7])
    addbox(g,F,'guard',gx,yf+s*5,10,6,3.6)
    ow=random.choice([40,48,54]); od=16; ofl=random.choice([3,4,4,5])
    ox=x0+ow/2+4
    addbox(g,F,'office',ox,yf+s*(11+od/2),ow,od,ofl*3.6); gfa+=ow*od*ofl; st['office']+=1
    pk_x0=ox+ow/2+8; pk_x1=min(x1-4,pk_x0+random.choice([40,55,70]))
    if pk_x1-pk_x0>20:
        ya,yb2=sorted((yf+s*10,yf+s*36)); parking(g,F,pk_x0,ya,pk_x1,yb2)
    if W>160:
        cw=random.choice([28,34]); addbox(g,F,'canteen',x1-cw/2-4,yf+s*22,cw,18,2*4.2); gfa+=cw*18*2
    fz0=yf+s*44; fz1=yb-s*20
    zy0,zy1=sorted((fz0,fz1)); zd=zy1-zy0; zw=W-12
    if zd<40 or zw<40: return
    typ=random.choices(['gable','multi'],[0.5,0.5])[0]
    nrow=2 if zd>230 else 1
    rowd=(zd-18*(nrow-1))/nrow
    facs=[]
    for r in range(nrow):
        cy=zy0+rowd/2+r*(rowd+18)
        if typ=='gable':
            ncol=1 if zw<250 else 2
            L=(zw-18*(ncol-1))/ncol*random.uniform(.9,.99)
            Wd=min(rowd*random.uniform(.86,.96),200)
            for k in range(ncol):
                cx=x0+6+L/2+k*(L+18) if ncol>1 else (x0+x1)/2
                f=fit(usable,cx,cy,L,Wd)
                if not f: continue
                L2,W2=f; L2=round(L2/6)*6; W2=round(W2/6)*6
                eave=random.choice([10,11,12,13.5]); rise=W2/2*math.tan(math.radians(random.choice([6,8,10])))
                rc=random.choice(ROOFS+['solar','solar'])
                facs.append((cx,cy,L2,W2)); addbox(g,F,'gable',cx,cy,L2,W2,eave,dict(r=R(rise,2),rc=rc))
                gfa+=L2*W2; st['gable']+=1
        else:
            L=min(zw*.96,random.choice([144,168,192,216,240]))
            Wd=min(rowd*.93,random.choice([84,96,108,120]))
            ncol=max(1,min(3,int((zw+18)//(L+18))))
            span=ncol*L+(ncol-1)*18; sx=(x0+x1)/2-span/2+L/2
            for k in range(ncol):
                cx=sx+k*(L+18)
                f=fit(usable,cx,cy,L,Wd)
                if not f: continue
                L2,W2=f; fl=random.choice([4,5,6,7,7,7])
                facs.append((cx,cy,L2,W2)); addbox(g,F,'multi',cx,cy,L2,W2,fl*4.5,dict(fl=fl,rc='white',sol=1 if random.random()<.7 else 0,ac=random.choice(['#6aa84f','#6aa84f','#3d7fc1','#c9ced2'])))
                gfa+=L2*W2*fl; st['multi']+=1
    if not facs:
        c=usable.centroid; bx0,by0,bx1,by1=usable.bounds
        f=fit(usable,c.x,c.y,(bx1-bx0)*.7,(by1-by0)*.6,10)
        if f:
            L2,W2=f; facs.append((c.x,c.y,L2,W2)); addbox(g,F,'gable',c.x,c.y,L2,W2,11,dict(r=R(W2/2*0.12,2),rc=random.choice(ROOFS))); gfa+=L2*W2; st['gable']+=1
    pav=[box(x0,min(yf,yf+s*42),x1,max(yf,yf+s*42)),box(x0,min(yb,yb-s*18),x1,max(yb,yb-s*18))]
    for cx,cy,L2,W2 in facs: pav.append(box(cx-L2/2,cy-W2/2,cx+L2/2,cy+W2/2).buffer(12,join_style=2))
    addL(g,'yard',F.geom(unary_union(pav).intersection(usable)),0.53)
    for cx,cy,L2,W2 in facs:
        fb=box(cx-L2/2,cy-W2/2,cx+L2/2,cy+W2/2)
        ring=fb.buffer(4.5,join_style=2).difference(fb.buffer(0.5,join_style=2))
        by=cy+s*(W2/2); nt=random.randint(2,6)
        for i in range(nt):
            tx=cx-L2/2+20+i*(min(18,(L2-40)/max(nt,1))); ty=by+s*7.5
            px,py=F.pt(tx,ty); trucks.append((g,R(px),R(py),R(F.a+90,1),i%4))
        dock=box(cx-L2/2,min(by,by+s*16),cx+L2/2,max(by,by+s*16))
        addL(g,'grass',F.geom(ring.difference(dock)),0.57)
        treeline(g,F.geom(fb.buffer(2.8,join_style=2).exterior),10,skip=F.geom(dock.buffer(2)),sc=.8)
    ybk=yb-s*10
    if random.random()<.8: addbox(g,F,'sub',x1-12,ybk,12,8,4)
    addbox(g,F,'tank',x1-30,ybk,11,11,random.choice([8,10,12]))
    if W>180 and random.random()<.6:
        addbox(g,F,'wh',x0+36,ybk,54,16,7,dict(r=1.6,rc=random.choice(ROOFS))); gfa+=54*16

# ------------------------------------------------------------------ roads with medians
def roads(g,D,ranh,cor,EDGE):
    lines=[LineString(p) for k in EDGE for p in D['L'].get(k,[]) if len(p)>1]
    tr=STRtree(lines); cbd=cor.boundary
    CL=[]
    for k in ('HTKT_GT_Timduong','V_GT_Tim duong'):
        for pts in D['L'].get(k,[]):
            ls=LineString(pts).intersection(ranh.buffer(-1))
            for sg in getattr(ls,'geoms',[ls]):
                if sg.geom_type=='LineString' and sg.length>30: CL.append(sg)
    recs=[]
    for sg in CL:
        n=max(2,int(sg.length//5)+1); ds=np.linspace(0,sg.length,n)
        S=[]
        for d in ds:
            p=sg.interpolate(d); a=sg.interpolate(max(0,d-1)); b=sg.interpolate(min(sg.length,d+1))
            tx,ty=b.x-a.x,b.y-a.y; nn=math.hypot(tx,ty) or 1; nx,ny=-ty/nn,tx/nn
            ray=LineString([(p.x-45*nx,p.y-45*ny),(p.x+45*nx,p.y+45*ny)])
            offs=[]
            for i in tr.query(ray):
                x=ray.intersection(lines[i])
                for q in getattr(x,'geoms',[x]):
                    if q.geom_type=='Point': offs.append((q.x-p.x)*nx+(q.y-p.y)*ny)
            xc=ray.intersection(cbd); ce=[(q.x-p.x)*nx+(q.y-p.y)*ny for q in getattr(xc,'geoms',[xc]) if q.geom_type=='Point']
            row=[]
            for sd in (1,-1):
                es=[v*sd for v in ce if v*sd>0.5]; e=min(es) if es else None
                c=sorted(v*sd for v in offs if v*sd>0.3 and (e is None or v*sd<e-0.8))
                c=[v for v in c if v<20]
                if len(c)>=2 and c[0]<6 and c[-1]-c[0]>=3: m,o=c[0],c[-1]
                elif c and c[-1]>=3: m,o=0,c[-1]
                else: m,o=0,(min(7.5,e-3) if e and e>6 else 6)
                row+= [m,o,(e if e else o+5)]
            S.append((p.x,p.y,nx,ny,row))
        A=np.array([s[4] for s in S]); k=4
        Sm=np.array([np.median(A[max(0,i-k):i+k+1],axis=0) for i in range(len(A))])
        recs.append((sg,S,Sm))
    carr=[];medq={};
    for idx,(sg,S,Sm) in enumerate(recs):
        mq=[]
        for i in range(len(S)-1):
            (x0,y0,nx0,ny0,_),(x1,y1,nx1,ny1,_)=S[i],S[i+1]; a,b=Sm[i],Sm[i+1]
            for sd,j in ((1,0),(-1,3)):
                carr.append(Polygon([(x0+sd*a[j]*nx0,y0+sd*a[j]*ny0),(x0+sd*a[j+1]*nx0,y0+sd*a[j+1]*ny0),(x1+sd*b[j+1]*nx1,y1+sd*b[j+1]*ny1),(x1+sd*b[j]*nx1,y1+sd*b[j]*ny1)]).buffer(0.05))
            if a[0]>0.5 and a[3]>0.5 and b[0]>0.5 and b[3]>0.5:
                mq.append(Polygon([(x0+a[0]*nx0,y0+a[0]*ny0),(x0-a[3]*nx0,y0-a[3]*ny0),(x1-b[3]*nx1,y1-b[3]*ny1),(x1+b[0]*nx1,y1+b[0]*ny1)]).buffer(0.05))
        if mq: medq[idx]=unary_union(mq)
    owid={i:float(np.median(Sm[:,1].tolist()+Sm[:,4].tolist())) for i,(sg,S,Sm) in enumerate(recs)}
    med=[];opened=[]
    for i,mp in medq.items():
        sg=recs[i][0]; cut=[]
        for j,(sj,_,_) in enumerate(recs):
            if j==i or sg.distance(sj)>3: continue
            pa,pb=nearest_points(sg,sj)
            def dirn(l,p):
                d=l.project(p); q0=l.interpolate(max(0,d-3)); q1=l.interpolate(min(l.length,d+3)); return math.atan2(q1.y-q0.y,q1.x-q0.x)
            da=abs((dirn(sg,pa)-dirn(sj,pb)+math.pi/2)%math.pi-math.pi/2)
            if da>math.radians(25): cut.append(sj.buffer(owid[j]+7,cap_style=2))
        mf=mp.difference(unary_union(cut)) if cut else mp
        mf=unary_union([q for q in polys(mf) if q.area>60])
        opened.append(mp.difference(mf)); med.append(mf)
    med=unary_union(med).intersection(cor)
    carr=unary_union(carr+opened).intersection(cor).difference(med)
    left=cor.difference(carr).difference(med)
    big=left.buffer(-5.5,join_style=2).buffer(5.5,join_style=2).intersection(left)
    extra_w=[]
    for p in polys(big):
        if p.area<4000: continue
        rr=p.minimum_rotated_rectangle; c=list(rr.exterior.coords)
        e1=math.dist(c[0],c[1]); e2=math.dist(c[1],c[2])
        Lr,Wr=(e1,e2) if e1>=e2 else (e2,e1)
        if Lr/Wr<4 or Wr<12: continue
        a,b=(c[0],c[1]) if e1>=e2 else (c[1],c[2])
        ux,uy=(b[0]-a[0])/Lr,(b[1]-a[1])/Lr; cx,cy=rr.centroid.x,rr.centroid.y
        ax=LineString([(cx-ux*Lr,cy-uy*Lr),(cx+ux*Lr,cy+uy*Lr)]).intersection(p.buffer(-6))
        for sg in getattr(ax,'geoms',[ax]):
            if sg.geom_type!='LineString' or sg.length<40: continue
            mk.append([R(v) for x,y in sg.coords for v in (x,y)])
            n=int(sg.length//40); nx,ny=-uy,ux
            for i in range(n+1):
                q=sg.interpolate(i*40); sd=1 if i%2 else -1; o=Wr/2-4.6
                lights.append([R(q.x+sd*o*nx),R(q.y+sd*o*ny),R(math.degrees(math.atan2(nx,-ny))+(180 if sd>0 else 0),1),1])
            d=random.uniform(10,50)
            while d<sg.length:
                q=sg.interpolate(d); sd=random.choice((1,-1)); o=Wr/4
                cars.append((g,R(q.x+sd*o*nx),R(q.y+sd*o*ny),R(math.degrees(math.atan2(uy,ux))+90,1))); d+=random.uniform(40,120)
        w=p.difference(p.buffer(-4,join_style=2)); extra_w.append(w)
        for sd in (1,-1):
            for i in range(int(Lr//10)):
                q=(cx-ux*Lr/2+ux*(i*10+5)+sd*(Wr/2-2)*-uy, cy-uy*Lr/2+uy*(i*10+5)+sd*(Wr/2-2)*ux)
                if w.contains(Point(q)): tree(g,q[0],q[1],random.uniform(.75,.95))
    carr=unary_union([carr,big]).difference(unary_union(extra_w)) if extra_w else unary_union([carr,big])
    walk=cor.difference(carr).difference(med)
    addL(g,'road',carr,0.36); addL(g,'walk',walk,0.46); addL(g,'median',med,0.62)
    # markings, lights, trees, traffic
    cp=prep(carr.buffer(0.5)); wp=prep(walk.buffer(-0.5)); mpp=prep(med.buffer(-0.4))
    for sg,S,Sm in recs:
        hasmed=np.median(Sm[:,0])>0.5 and np.median(Sm[:,3])>0.5
        def offline(fn):
            out=[];cur=[]
            for (x,y,nx,ny,_),a in zip(S,Sm):
                o=fn(a)
                if o is None:
                    if len(cur)>1: out.append(cur)
                    cur=[]; continue
                px,py=x+o*nx,y+o*ny
                if cp.contains(Point(px,py)): cur.append((px,py))
                else:
                    if len(cur)>1: out.append(cur)
                    cur=[]
            if len(cur)>1: out.append(cur)
            return out
        lanes=[]
        if hasmed:
            for sd,j in ((1,0),(-1,3)):
                lanes+=[(sd,f) for f in (lambda a,sd=sd,j=j:sd*(a[j]+(a[j+1]-a[j])*.25),lambda a,sd=sd,j=j:sd*(a[j]+(a[j+1]-a[j])*.75))]
                for pl in offline(lambda a,sd=sd,j=j:sd*(a[j]+(a[j+1]-a[j])/2) if a[j+1]-a[j]>6 else None): mk.append([R(v) for q in pl for v in q])
        else:
            lanes=[(1,lambda a:(a[1])*.5),(-1,lambda a:-(a[4])*.5)]
            for pl in offline(lambda a:0.0): mk.append([R(v) for q in pl for v in q])
        # traffic
        for sd,fn in lanes:
            for pl in offline(fn):
                ls=LineString(pl); d=random.uniform(10,60)
                while d<ls.length-5:
                    p=ls.interpolate(d); q=ls.interpolate(min(ls.length,d+1))
                    ang=math.degrees(math.atan2(q.y-p.y,q.x-p.x))+(0 if sd>0 else 180)
                    # cars drive on right: lane side sd>0 is left of centerline direction -> reverse
                    ang+=180
                    if random.random()<.18: trucks.append((g,R(p.x),R(p.y),R(ang,1),random.randint(0,3)))
                    else: cars.append((g,R(p.x),R(p.y),R(ang+90,1)))
                    d+=random.uniform(35,110)
        # lights + sidewalk trees
        acc=0
        for i in range(0,len(S),8):
            x,y,nx,ny,_=S[i]; a=Sm[i]; ang=math.degrees(math.atan2(nx,-ny))
            if hasmed and mpp.contains(Point(x,y)): lights.append([R(x),R(y),R(ang,1),2])
            elif not hasmed:
                for sd,j in ((1,1),(-1,4)):
                    if (i//8)%2==(0 if sd>0 else 1):
                        px,py=x+sd*(a[j]+0.8)*nx,y+sd*(a[j]+0.8)*ny
                        if wp.contains(Point(px,py)): lights.append([R(px),R(py),R(ang+(180 if sd>0 else 0),1),1])
        for i in range(0,len(S),2):
            x,y,nx,ny,_=S[i]; a=Sm[i]
            for sd,j in ((1,1),(-1,4)):
                if a[j+1]-a[j]>=3.5:
                    px,py=x+sd*(a[j]+2.0)*nx,y+sd*(a[j]+2.0)*ny
                    if wp.contains(Point(px,py)): tree(g,px,py,random.uniform(.75,.95))
            if hasmed and i%4==0 and a[0]+a[3]>=2.5 and mpp.contains(Point(x,y)): tree(g,x,y,random.uniform(.5,.65))
    return carr

# ------------------------------------------------------------------ infrastructure lots
def place(lr,F,g,t,u,v,L,W,h,extra=None,ang=0,shrink=True):
    x0,y0,x1,y1=lr.bounds; cx=x0+(x1-x0)*u; cy=y0+(y1-y0)*v
    pp=lr.buffer(-1)
    for i in range(6):
        Lr,Wr=(L,W) if ang%180==0 else (W,L)
        if pp.contains(box(cx-Lr/2,cy-Wr/2,cx+Lr/2,cy+Wr/2)):
            return addbox(g,F,t,cx,cy,L,W,h,extra,ang),(cx,cy,Lr,Wr)
        if not shrink: break
        L*=.88;W*=.88
    return None,None
def lot_base(g,lot,kind,h=0.5,belt=5,trees=9,fh=2.2):
    addL(g,kind,lot.buffer(-belt,join_style=2),h)
    addL(g,'belt',lot.difference(lot.buffer(-belt,join_style=2)),0.56)
    fence(lot.buffer(-0.6,join_style=2),fh)
    r=lot.buffer(-belt/2,join_style=2)
    if r.geom_type=='Polygon' and trees: treeline(g,r.exterior,trees)
def substation(g,lot):
    lot_base(g,lot,'gravel',belt=3,trees=0,fh=2.6)
    F,lr=frame_of(lot); x0,y0,x1,y1=lr.buffer(-4).bounds; L=x1-x0; W=y1-y0
    # control building at one end, two transformer bays, gantries
    addbox(g,F,'bldg',x0+L*.13,(y0+y1)/2,L*.2,W*.55,7.5,dict(fl=2))
    for k,v in enumerate((.3,.7)):
        cy=y0+W*v
        addbox(g,F,'xfmr',x0+L*.45,cy,7,5,4.5)
        addbox(g,F,'gantry',x0+L*.72,cy,1,W*.36,14)
        addbox(g,F,'gantry',x0+L*.9,cy,1,W*.36,14)
    addbox(g,F,'bus',x0+L*.81,(y0+y1)/2,L*.2,W*.8,10)
def basins(g,F,cx,cy,L,W,h,n,wc,ang=0): return addbox(g,F,'basin',cx,cy,L,W,h,dict(n=n,wc=wc),ang)
def water_plant(g,F,lr,region,label):
    """region in frame coords (x0,y0,x1,y1) – clean-water treatment plant"""
    x0,y0,x1,y1=region; L=x1-x0; W=y1-y0
    addL(g,'conc',F.geom(box(x0,y0,x1,y1).intersection(lr.buffer(-6))),0.52)
    basins(g,F,x0+L*.22,y0+W*.30,L*.32,W*.42,4,3,1)        # sedimentation
    basins(g,F,x0+L*.22,y0+W*.72,L*.32,W*.30,3.5,6,1)      # filters
    addbox(g,F,'clwt',x0+L*.62,y0+W*.30,L*.34,W*.40,3.2)   # clear water tank (covered, grassed)
    addbox(g,F,'hut',x0+L*.58,y0+W*.72,L*.22,W*.2,6,dict(rc='teal'))
    addbox(g,F,'hut',x0+L*.85,y0+W*.72,L*.14,W*.16,5,dict(rc='teal'))
    addbox(g,F,'tank',x0+L*.88,y0+W*.30,9,9,14)
def wwtp(g,F,lr,region,lagoon=True):
    x0,y0,x1,y1=region; L=x1-x0; W=y1-y0
    addL(g,'conc',F.geom(box(x0,y0,x1,y1).intersection(lr.buffer(-6))),0.52)
    basins(g,F,x0+L*.20,y0+W*.25,L*.30,W*.36,4.5,4,2)      # aeration
    basins(g,F,x0+L*.20,y0+W*.68,L*.30,W*.34,4,3,2)        # equalisation/anoxic
    d=min(L*.16,W*.28,24)
    addbox(g,F,'clar',x0+L*.47,y0+W*.25,d,d,4.5)
    addbox(g,F,'clar',x0+L*.47,y0+W*.25+d*1.15,d,d,4.5)
    basins(g,F,x0+L*.47,y0+W*.82,L*.14,W*.22,4,2,1)        # disinfection
    if lagoon:
        lg=box(x0+L*.62,y0+W*.08,x0+L*.97,y0+W*.92).intersection(lr.buffer(-8))
        for p in polys(lg):
            addL(g,'liner',F.geom(p),0.55); addL(g,'tw1',F.geom(p.buffer(-2.5,join_style=2)),0.75)
    addbox(g,F,'hut',x0+L*.08,y0+W*.95,L*.12,W*.08,4.5,dict(rc='teal'))
    addbox(g,F,'hut',x0+L*.33,y0+W*.95,L*.10,W*.08,4.5,dict(rc='teal'))
def kt_lot(g,lot,mode):
    lot_base(g,lot,'conc',belt=6,trees=8)
    F,lr=frame_of(lot); x0,y0,x1,y1=lr.buffer(-8).bounds; L=x1-x0
    if mode=='both':
        water_plant(g,F,lr,(x0,y0,x0+L*.42,y1),'cap')
        wwtp(g,F,lr,(x0+L*.46,y0,x1,y1))
        addbox(g,F,'bldg',x0+L*.44,y1-8,26,12,7.2,dict(fl=2))
    elif mode=='wwtp':
        wwtp(g,F,lr,(x0,y0,x1,y1),lagoon=False)
    elif mode=='lagoon':
        for p in polys(lr.buffer(-10,join_style=2)):
            q=p.buffer(-4,join_style=2)
            addL(g,'liner',F.geom(p),0.55); addL(g,'tw1',F.geom(q),0.75)
            # split into two cells
            qx0,qy0,qx1,qy1=q.bounds; mid=(qx0+qx1)/2
            addL(g,'conc',F.geom(box(mid-1.2,qy0,mid+1.2,qy1).intersection(q)),0.9)
    elif mode=='admin':
        addbox(g,F,'bldg',(x0+x1)/2,y0+(y1-y0)*.35,L*.6,14,7.2,dict(fl=2))
        addbox(g,F,'hut',(x0+x1)/2,y0+(y1-y0)*.78,L*.4,12,5,dict(rc='teal'))
def security(g,lot):
    lot_base(g,lot,'yard',belt=5,trees=8)
    F,lr=frame_of(lot); x0,y0,x1,y1=lr.buffer(-7).bounds; L=x1-x0; W=y1-y0
    addbox(g,F,'bldg',(x0+x1)/2,y0+11,L*.7,17,5*3.6,dict(fl=5,ac='#b8322a'))
    addbox(g,F,'garage',x0+L*.3,y0+W*.42,L*.5,16,7.5)
    for i in range(4):
        tx=x0+L*.3-L*.18+i*L*.12; trucks.append((g,*[R(v) for v in F.pt(tx,y0+W*.42+16)],R(F.a+90,1),4))
    addbox(g,F,'drill',x0+L*.82,y0+W*.42,7,7,22)
    addbox(g,F,'flag',(x0+x1)/2,y0+W*.27,1,1,14)
    pitch=box(x0+L*.12,y0+W*.62,x1-L*.12,y1-4)
    addL(g,'turf',F.geom(pitch),0.6)
    parking(g,F,x1-30,y0+22,x1-2,y0+W*.33)
def parklot(g,lot,trucks_share=.45):
    lot_base(g,lot,'park0',belt=5,trees=8)
    F,lr=frame_of(lot); x0,y0,x1,y1=lr.buffer(-7).bounds; L=x1-x0; W=y1-y0
    xs=x0+L*(1-trucks_share)
    pk=lr.buffer(-7)
    # cars section with solar canopies over every other double row
    yy=y0+12; k=0
    addbox(g,F,'hut',x0+10,y0+5,16,8,4,dict(rc='blue'))
    while yy+19<=y1-2:
        cand=box(x0+2,yy,xs-4,yy+19)
        if pk.contains(cand):
            parking(g,F,x0+2,yy,xs-4,yy+11,.85)
            if k%2==0: addbox(g,F,'canopy',(x0+xs)/2-1,yy+5.5,xs-x0-8,10,3.2)
        yy+=19; k+=1
    # trucks section: angled bays
    addL(g,'yard',F.geom(box(xs,y0,x1,y1).intersection(pk)),0.54)
    yy=y0+6
    while yy<y1-6:
        for cx in (xs+L*trucks_share*.3,xs+L*trucks_share*.75):
            if pk.contains(Point(cx,yy)) and random.random()<.85:
                px,py=F.pt(cx,yy); (buses if random.random()<.35 else trucks).append((g,R(px),R(py),R(F.a,1),random.randint(0,3)))
        yy+=4.6
def cemetery(g,lot):
    lot_base(g,lot,'gravel',belt=4,trees=7,fh=2.0)
    F,lr=frame_of(lot); ip=lr.buffer(-7,join_style=2); x0,y0,x1,y1=ip.bounds
    cx,cy=(x0+x1)/2,(y0+y1)/2
    paths=unary_union([box(cx-2,y0,cx+2,y1),box(x0,cy-2,x1,cy+2)])
    addL(g,'walk',F.geom(paths.intersection(ip)),0.6)
    pp=prep(ip.difference(paths.buffer(1.5)).difference(Point(cx,cy).buffer(9)))
    y=y0+2
    while y<y1-1:
        x=x0+2
        while x<x1-1:
            if pp.contains(box(x-1,y-1.4,x+1,y+1.4)) and random.random()<.9:
                px,py=F.pt(x,y); graves.append((g,R(px),R(py),R(F.a,0)))
            x+=2.9
        y+=4.0
    addbox(g,F,'mono',cx,cy,4,4,9)
    addL(g,'walk',F.geom(Point(cx,cy).buffer(8)),0.62)
def lake_park(g,park,lake=None):
    if lake is None:
        core=park.buffer(-26,join_style=1)
        core=unary_union([core]+[Point(core.exterior.interpolate(random.uniform(0,core.exterior.length))).buffer(random.uniform(8,16)) for _ in range(10)] if core.geom_type=='Polygon' else [core])
        lake=core.buffer(8,resolution=24).buffer(-14,resolution=24).buffer(6,resolution=24).intersection(park.buffer(-14))
    lake=unary_union([p for p in polys(lake)])
    addL(g,'grass',park.difference(lake.buffer(2.5)),0.55)
    addL(g,'lake',lake,0.3)
    edge=lake.buffer(2.5).difference(lake); addL(g,'stone',edge,0.6)
    prom=lake.buffer(8).difference(lake.buffer(4.5)).intersection(park.buffer(-2)); addL(g,'walk',prom,0.58)
    for p in polys(lake.buffer(11)):
        treeline(g,p.exterior,9,sc=.95)
    scatter(g,park.difference(lake.buffer(14)),11,3,(.8,1.35))
    # pavilions along shore
    for p in polys(lake):
        ex=p.exterior; n=max(1,int(ex.length//260))
        for i in range(n):
            q=ex.interpolate((i+.3)*ex.length/n); addbox(g,Frame(0,Point(0,0)),'pav',q.x,q.y,7,7,4.2)
    return lake
def pylons(g,pts):
    ls=LineString(pts); n=int(ls.length//320)+1; P=[]
    for i in range(n+1):
        q=ls.interpolate(i*ls.length/n); a=ls.interpolate(min(ls.length,i*ls.length/n+1)); b=ls.interpolate(max(0,i*ls.length/n-1))
        ang=math.degrees(math.atan2(a.y-b.y,a.x-b.x)); P.append((q.x,q.y,ang))
        boxes.append(dict(g=g,t='pylon',c=[R(q.x),R(q.y)],a=R(ang,1),l=10,w=10,h=42))
    for k in range(len(P)-1):
        for off,hh in ((-6,30),(6,30),(-4.5,36),(4.5,36),(-6,24),(6,24)):
            w=[]
            for (x,y,a) in P[k:k+2]:
                ra=math.radians(a); w+= [R(x-math.sin(ra)*off),R(y+math.cos(ra)*off),hh]
            wires.append(w)

# ------------------------------------------------------------------ main
REG={}
EDGE={1:['V_GT_long duong','HTKT_GT_Longduong','V_GT PHAN CÁH'],2:['HTKT_GT_Longduong','V_GT_long duong']}
for g,D in ((1,D1),(2,D2)):
    C=cls[g]
    ranh=unary_union([p for p in polys(unary_union([p for k in C['ranh'] for p in D['P'].get(k,[])])) if p.area>50000])
    for p in polys(ranh): ranhs.append(dict(g=g,r=rings(p)[0]))
    ind=U(D,C['ind']); svc=U(D,C['svc']); green=U(D,C['green']); water=U(D,C['water']); util=U(D,C['util'])
    lots_all=unary_union([ind,svc,util,green,water])
    extra=[p for k in ('V_GT_He duong','V_GT_long duong') for p in D['P'].get(k,[])]
    region=unary_union([ranh,lots_all.buffer(22,join_style=2).buffer(-22,join_style=2)]+extra)
    region=unary_union([p for p in polys(region) if p.area>50000])
    cor=region.difference(lots_all)
    ranh=region; REG[g]=unary_union([region,lots_all])
    from shapely.ops import linemerge
    RL=unary_union([LineString(p) for p in D['L'].get('HTKT_GT_Duongsatquocgia',[]) if len(p)>1])
    for rl0 in getattr(RL,'geoms',[RL]) if not RL.is_empty else []:
        rl=rl0.intersection(region.buffer(60))
        if rl.is_empty: continue
        rz=rl.buffer(13,cap_style=2).difference(lots_all); cor=cor.difference(rz)
        addL(g,'grass',rz,0.5); addL(g,'ballast',rl.buffer(3.4,cap_style=2).intersection(rz),0.75)
        allr=unary_union([region,rz,lots_all])
        gap=allr.buffer(30,join_style=2).buffer(-30,join_style=2).difference(allr).intersection(rl.buffer(50))
        gap=unary_union([q for q in polys(gap) if q.area>200])
        if not gap.is_empty: addL(g,'grass',gap,0.5); scatter(g,gap.buffer(-3),14,4,(.8,1.1))
        for sg in getattr(rl,'geoms',[rl]):
            for off in (-0.75,0.75):
                o=sg.parallel_offset(off,'left')
                for q in getattr(o,'geoms',[o]):
                    if q.length>10: rails.append([R(v) for x,y in q.coords for v in (x,y)])
    if g==2: cor=unary_union([cor,U(D,['Duong cong vu']).intersection(ranh)])
    roads(g,D,ranh,cor,EDGE[g])
    special=[]
    if g==1:
        kt=[p for p in polys(U(D,['H-HTKT']))]
        kt1=min(kt,key=lambda p:p.area); kt2=max(kt,key=lambda p:p.area)
        substation(g,kt1); kt_lot(g,kt2,'both'); special+=[kt1,kt2]
        bx=U(D,['H-bai xe']); parklot(g,max(polys(bx),key=lambda p:p.area)); special.append(bx)
        cx7=U(D,['CXCC']).difference(U(D,['HT_DAT_Ditich_tongiao']).buffer(4))
        lake_park(g,cx7); special.append(U(D,['CXCC']))
        for pts in D['L']['HTKT_CD_tuyen110kV']: pylons(g,pts)
        for pts in D['L']['HTKT_CD_Hanhlangcaothe']:
            if len(pts)==3: pylons(g,[(x,y-10) for x,y in pts])
    else:
        ktp=sorted([p for h in D['H']['QHDH_DAT_HTKT_Hatangkhac'] for p in polys(h)],key=lambda p:-p.area)
        kt_lot(g,ktp[0],'wwtp'); kt_lot(g,ktp[1],'lagoon'); kt_lot(g,ktp[2],'admin'); special+=ktp
        an=U(D,['V_QHPK_QHDD_ An ninh']); security(g,max(polys(an),key=lambda p:p.area)); special.append(an)
        pk=U(D,['QHCT Bai Xe']); parklot(g,max(polys(pk),key=lambda p:p.area)); special.append(pk)
        nt=U(D,['@-Nghia trang HTr']).buffer(0.5).buffer(-0.5)
        for p in polys(nt):
            if p.area>1500: cemetery(g,p)
            else: lot_base(g,p,'gravel',belt=2,trees=0)
        special.append(nt)
        cxt=max(polys(U(D,['cxtt'])),key=lambda p:p.area)
        houses=U(D,['NHA']).buffer(6)
        lk=unary_union([Polygon(p).buffer(0) for p in D['L']['Hồ bán ngập'] if cxt.contains(Polygon(p).centroid)])
        lake_park(g,cxt.difference(houses).difference(U(D,['Duong cong vu'])),lk); special.append(cxt)
    spec=unary_union(special)
    other_util=util.difference(spec).difference(U(D,['Duong cong vu']) if g==2 else Polygon())
    addL(g,'util',other_util,0.5); addL(g,'water',water.difference(spec),0.42)
    gen_green=green.difference(spec); addL(g,'belt',gen_green,0.55); scatter(g,gen_green,7,2)
    for lot in polys(ind):
        if lot.area<5000: continue
        P=lotparams(D,lot,'ind')
        addL(g,'grass',lot,0.5)
        ang=axis(lot); c=lot.centroid; F=Frame(ang,c)
        lr=rotate(lot,-ang,origin=c); x0,y0,x1,y1=lr.bounds
        depth=y1-y0; rows=[(y0,y1,True)] if depth<=360 else [(y0,(y0+y1)/2,True),((y0+y1)/2,y1,False)]
        for ya,yb,fl in rows:
            xs=[x0]
            while x1-xs[-1]>0:
                w=random.choice([120,140,160,180,210,240])
                if x1-(xs[-1]+w)<110: xs.append(x1); break
                xs.append(xs[-1]+w)
            for i in range(len(xs)-1):
                pp=lr.intersection(box(xs[i],ya,xs[i+1],yb))
                pp=max(polys(pp),key=lambda q:q.area,default=None)
                if pp is None or pp.area<8000:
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


def interchange(carr,walk,med,MAIN,zfun,segs):
    out=pickle.load(open('r/nw_lines.pkl','rb'))
    bx=box(-1950,1050,-1050,2000)
    C=[LineString(p) for k in ('V_GT_He duong','V_GT_long duong','V_GT PHAN CÁH') for p in out.get(k,[]) if len(p)>1]
    C=[c for c in C if c.intersects(bx) and c.length>8]
    tr=STRtree(C); quads=[]
    for ci,c in enumerate(C):
        n=max(2,int(c.length//3)+1); prev=None
        for d in np.linspace(0,c.length,n):
            p=c.interpolate(d); a=c.interpolate(max(0,d-1)); b=c.interpolate(min(c.length,d+1))
            t=np.array([b.x-a.x,b.y-a.y]); t/=np.linalg.norm(t)+1e-9
            best=None
            for j in tr.query(p.buffer(14)):
                j=int(j)
                if j==ci: continue
                o=C[j]; sj=o.project(p); q=o.interpolate(sj); dd=p.distance(q)
                if not(5.5<=dd<=14): continue
                q0=o.interpolate(max(0,sj-1)); q1=o.interpolate(min(o.length,sj+1)); u=np.array([q1.x-q0.x,q1.y-q0.y]); u/=np.linalg.norm(u)+1e-9
                if abs(t@u)<0.94: continue
                v=np.array([q.x-p.x,q.y-p.y])/dd
                if abs(v@t)>0.3: continue
                if best is None or dd<best[0]: best=(dd,j,q)
            cur=(p,best) if best else None
            if prev and cur and prev[1][1]==cur[1][1] and ci<cur[1][1]:
                quads.append((prev[0],p,cur[1][2],prev[1][2]))
            prev=cur
    dfp=[LineString([(q[0],q[1]) for q in dk]).buffer((dk[0][5]+dk[0][6])/2+1.5,cap_style=2) for dk in decks if len(dk)>1]
    existing=unary_union([carr,walk,med]+dfp).buffer(1.5)
    ex_ok=prep(existing)
    ring=[(-1434,1416,184.5),(-1434,1473,154.5)]
    def ldir(L,p):
        s_=L.project(p); a=L.interpolate(max(0,s_-2)); b=L.interpolate(min(L.length,s_+2)); v=np.array([b.x-a.x,b.y-a.y]); return v/(np.linalg.norm(v)+1e-9)
    LS=[g for g in segs if g.distance(bx)<80]
    def zf(p,t):
        w=[1/64.0**3];z=[0.0]
        for cx,cy,r in ring:
            dd=math.hypot(p.x-cx,p.y-cy); dr=abs(dd-r)
            if dr<45:
                tg=np.array([-(p.y-cy),p.x-cx])/max(dd,1e-6)
                if abs(tg@t)>0.8: w.append(1/(dr+4)**3); z.append(7.0)
        for g in LS:
            dg=g.distance(p)
            if dg<60 and abs(ldir(g,p)@t)>0.82:
                w.append(1/(dg+4)**3); z.append(zfun(g.interpolate(g.project(p))))
        return float(np.dot(w,z)/sum(w))
    flat=[];k=0
    for a,b,c2,d2 in quads:
        poly=Polygon([(a.x,a.y),(b.x,b.y),(c2.x,c2.y),(d2.x,d2.y)])
        if not poly.is_valid or poly.area<2: continue
        if ex_ok.contains(poly.centroid): continue
        t=np.array([b.x-a.x,b.y-a.y]); t/=np.linalg.norm(t)+1e-9
        zs=[zf(q,t) for q in (a,b,c2,d2)]
        if max(zs)<0.8: flat.append(poly.buffer(0.05)); continue
        ramps.append([R(v) for q,zz in zip((a,b,c2,d2),zs) for v in (q.x,q.y,zz)])
        k+=1
        if k%7==0 and min(zs)>3: cc=poly.centroid; rpiers.append([R(cc.x),R(cc.y),R(min(zs),2)])
        if random.random()<.05:
            cc=poly.centroid; dcars.append([R(cc.x),R(cc.y),R(sum(zs)/4+0.5,2),R(math.degrees(math.atan2(t[1],t[0])),1)])
    print('interchange quads',len(quads),'elevated',len(ramps),'flat',len(flat))
    return unary_union([carr]+flat)

def ext_roads():
    sat=Polygon([q for q in [[-4651,-1349],[-4600,3681],[2846,3606],[2796,-1424]]]).buffer(-250)
    inside=unary_union(list(REG.values())).buffer(3)
    LN=[];CLs=[]
    for D,ks,hs in ((D1,['V_GT_long duong','HTKT_GT_Longduong','V_GT PHAN CÁH'],['V_GT_He duong','L-Viahe 156']),(D2,['HTKT_GT_Longduong','V_GT_long duong'],['V_GT_He duong'])):
        for k in ks+hs:
            for p in D['L'].get(k,[]):
                if len(p)>1: LN.append((LineString(p),k in hs))
        for k in ('HTKT_GT_Timduong','V_GT_Tim duong'):
            for p in D['L'].get(k,[]):
                if len(p)>1: CLs.append(LineString(p))
    lines=[l for l,_ in LN]; isH=[h for _,h in LN]; tr=STRtree(lines)
    CLu=unary_union(CLs)   # dedupe duplicates between files
    segs=[]
    for c in getattr(CLu,'geoms',[CLu]):
        x=c.intersection(sat).difference(inside)
        for sg in getattr(x,'geoms',[x]):
            if sg.geom_type=='LineString' and sg.length>40: segs.append(sg)
    # --- identify expressway main carriageways (middle two of four parallel lines on the west)
    from shapely.ops import linemerge
    cand=[sg for sg in segs if sg.bounds[2]<-1300 and sg.length>90 and 55<=(math.degrees(math.atan2(sg.coords[-1][1]-sg.coords[0][1],sg.coords[-1][0]-sg.coords[0][0]))%180)<=88]
    chains=linemerge(unary_union(cand)); chains=list(getattr(chains,'geoms',[chains]))
    def xat(c,y):
        x=c.intersection(LineString([(-3000,y),(0,y)]))
        return x.x if x.geom_type=='Point' else (x.geoms[0].x if hasattr(x,'geoms') and len(x.geoms) else None)
    chains=[c for c in chains if xat(c,1000) is not None]; chains.sort(key=lambda c:xat(c,1000))
    CEN=Point(-1434,1445)
    def extend(c,to):
        ce=list(c.coords)
        if ce[0][1]>ce[-1][1]: ce=ce[::-1]
        return LineString(ce+[to])
    E1=chains[3] if len(chains)>=4 else chains[-1]; E2=chains[2]
    EX=[extend(E1,(-1335,2150)),extend(E2,(-1432,2150))]
    Cc=[chains[1]]
    MAIN=[E1,E2]+Cc
    Eext=EX[0]
    print('expressway',[round(c.length) for c in EX],'collector',[round(c.length) for c in Cc])
    def zE(L,p):
        s_=L.project(p); sc_=L.project(CEN); s7=L.project(Point(xat(L,715),715)); d=s_-sc_
        if d>=0: return max(0.0,14.0 if d<=230 else 14.0*(1-(d-230)/380))
        d=-d
        if d<=230: return 14.0
        if d<=450: return 14.0-6.0*(d-230)/220
        if s_>=s7: return 8.0
        return max(0.0,8.0*(1-(s7-s_)/230))
    def zC(c,p):
        y=c.interpolate(c.project(p)).y
        d=max(900-y,y-1200,0); return max(0.0,8.0*(1-d/230))
    def zfun(p):
        for L in EX:
            if L.distance(p)<1.0: return zE(L,p)
        for c in Cc:
            if c.distance(p)<1.0: return zC(c,p)
        return 0.0
    carr=[];med=[];walk=[];recs=[]
    for sg in segs:
        n=max(2,int(sg.length//6)+1); S=[]
        for d in np.linspace(0,sg.length,n):
            p=sg.interpolate(d); a=sg.interpolate(max(0,d-1)); b=sg.interpolate(min(sg.length,d+1))
            tx,ty=b.x-a.x,b.y-a.y; nn=math.hypot(tx,ty) or 1; nx,ny=-ty/nn,tx/nn
            ray=LineString([(p.x-45*nx,p.y-45*ny),(p.x+45*nx,p.y+45*ny)])
            offs=[]
            for i in tr.query(ray):
                xx=ray.intersection(lines[i])
                for q in getattr(xx,'geoms',[xx]):
                    if q.geom_type=='Point': offs.append(((q.x-p.x)*nx+(q.y-p.y)*ny,isH[i]))
            row=[]
            for sd in (1,-1):
                c=sorted((v*sd,h) for v,h in offs if v*sd>0.3)
                chain=[];last=0
                for v,h in c:
                    if v-last>16: break
                    chain.append((v,h)); last=v
                vs=[v for v,_ in chain]
                if not vs: row+=[0,6,7]; continue
                m=0
                if vs[0]<6 and len(vs)>=2 and not chain[0][1]: m=vs[0]; vs=vs[1:]; chain=chain[1:]
                hv=[v for v,h in chain if h]
                cv=[v for v,h in chain if not h]
                if hv and cv and max(cv)<max(hv): o,e=max(cv),max(hv)
                elif len(vs)>=2 and vs[-1]-vs[-2]<=9 and vs[-2]>=3: o,e=vs[-2],vs[-1]
                else: o,e=vs[-1],vs[-1]
                if o-m<3: m=0
                row+=[m,o,e]
            S.append((p.x,p.y,nx,ny,row))
        A=np.array([q[4] for q in S]); k=4
        Sm=np.array([np.median(A[max(0,i-k):i+k+1],axis=0) for i in range(len(A))])
        Z=[zfun(Point(q[0],q[1])) for q in S]
        recs.append((sg,S,Sm))
        if max(Z)>0.3:
            dk=[];
            for (x,y,nx,ny,_),a,z in zip(S,Sm,Z):
                if z<=0.3:
                    if len(dk)>1: decks.append(dk)
                    dk=[]; continue
                dk.append([R(x),R(y),R(z,2),R(nx,4),R(ny,4),R(a[1]+0.6),R(a[4]+0.6)])
            if len(dk)>1: decks.append(dk)
            for i,((x,y,nx,ny,_),a,z) in enumerate(zip(S,Sm,Z)):
                if z>0.3 and i%9==4:
                    for o in (-a[4]*.5,a[1]*.5):
                        dcars.append([R(x+o*nx),R(y+o*ny),R(z+0.5,2),R(math.degrees(math.atan2(ny,nx))+(0 if o>0 else 180),1)])
        for i in range(len(S)-1):
            (x0,y0,nx0,ny0,_),(x1,y1,nx1,ny1,_)=S[i],S[i+1]; a,b=Sm[i],Sm[i+1]
            if Z[i]>0.3 or Z[i+1]>0.3: continue
            def q(j0,j1,sd):
                return Polygon([(x0+sd*a[j0]*nx0,y0+sd*a[j0]*ny0),(x0+sd*a[j1]*nx0,y0+sd*a[j1]*ny0),(x1+sd*b[j1]*nx1,y1+sd*b[j1]*ny1),(x1+sd*b[j0]*nx1,y1+sd*b[j0]*ny1)]).buffer(0.05)
            for sd,j in ((1,0),(-1,3)):
                carr.append(q(j,j+1,sd))
                if b[j+2]-b[j+1]>1 and a[j+2]-a[j+1]>1: walk.append(q(j+1,j+2,sd))
            if min(a[0],a[3],b[0],b[3])>0.5:
                med.append(Polygon([(x0+a[0]*nx0,y0+a[0]*ny0),(x0-a[3]*nx0,y0-a[3]*ny0),(x1-b[3]*nx1,y1-b[3]*ny1),(x1+b[0]*nx1,y1+b[0]*ny1)]).buffer(0.05))
    elev=unary_union([LineString([(q[0],q[1]) for q in dk]).buffer(max(max(q[5],q[6]) for q in dk)+1,cap_style=2) for dk in decks]) if decks else Polygon()
    carr=unary_union(carr).difference(inside); med=unary_union(med).difference(inside)
    # open medians where other external roads cross
    cuts=[]
    for i,(sg,_,_) in enumerate(recs):
        for j,(sj,_,Smj) in enumerate(recs):
            if i<j and sg.distance(sj)<3:
                pa,pb=nearest_points(sg,sj)
                cuts.append(pa.buffer(float(np.median(Smj[:,1]))+8))
    if cuts:
        cu=unary_union(cuts); carr=unary_union([carr,med.intersection(cu)]); med=med.difference(cu)
    med=unary_union([p for p in polys(med) if p.area>40])
    carr=carr.difference(med)
    walk=unary_union(walk).difference(inside).difference(carr).difference(med)
    RLx=unary_union([LineString(p) for p in D1['L'].get('HTKT_GT_Duongsatquocgia',[]) if len(p)>1]).intersection(sat).difference(inside.buffer(40))
    if not RLx.is_empty:
        rzx=RLx.buffer(7,cap_style=2); carr=carr.difference(rzx); med=med.difference(rzx); walk=walk.difference(rzx)
        addL(3,'grass',rzx,0.45); addL(3,'ballast',RLx.buffer(3.4,cap_style=2),0.7)
        for sg in getattr(RLx,'geoms',[RLx]):
            for off in (-0.75,0.75):
                o=sg.parallel_offset(off,'left')
                for q in getattr(o,'geoms',[o]):
                    if q.length>10: rails.append([R(v) for x,y in q.coords for v in (x,y)])
    carr=interchange(carr,walk,med,MAIN,zfun,segs+EX)
    allx=unary_union([carr,walk,med])
    gapf=allx.buffer(7,join_style=2).buffer(-7,join_style=2).difference(allx).difference(inside)
    gapf=unary_union([p for p in polys(gapf) if p.area>80])
    med=unary_union([med,gapf])
    addL(3,'road',carr,0.3); addL(3,'walk',walk,0.4); addL(3,'median',med,0.58)
    cp=prep(carr.buffer(0.3)); wp=prep(walk.buffer(-0.3)); mpp=prep(med.buffer(-0.3))
    med=med.difference(elev)
    for sg,S,Sm in recs:
        hasmed=np.median(Sm[:,0])>0.5 and np.median(Sm[:,3])>0.5
        def offline(fn):
            out=[];cur=[]
            for (x,y,nx,ny,_),a in zip(S,Sm):
                o=fn(a); px,py=x+o*nx,y+o*ny
                if cp.contains(Point(px,py)): cur.append((px,py))
                else:
                    if len(cur)>1: out.append(cur)
                    cur=[]
            if len(cur)>1: out.append(cur)
            return out
        lanes=[]
        if hasmed:
            for sd,j in ((1,0),(-1,3)):
                lanes+=[(sd,lambda a,sd=sd,j=j:sd*(a[j]+(a[j+1]-a[j])*.3)),(sd,lambda a,sd=sd,j=j:sd*(a[j]+(a[j+1]-a[j])*.7))]
                for pl in offline(lambda a,sd=sd,j=j:sd*(a[j]+(a[j+1]-a[j])/2)): mk.append([R(v) for q in pl for v in q])
        else:
            lanes=[(1,lambda a:a[1]*.5),(-1,lambda a:-a[4]*.5)]
            for pl in offline(lambda a:0.0): mk.append([R(v) for q in pl for v in q])
        for sd,fn in lanes:
            for pl in offline(fn):
                ls=LineString(pl); d=random.uniform(10,60)
                while d<ls.length-5:
                    p=ls.interpolate(d); q=ls.interpolate(min(ls.length,d+1))
                    ang=math.degrees(math.atan2(q.y-p.y,q.x-p.x))+(0 if sd>0 else 180)+180
                    if random.random()<.25: trucks.append((3,R(p.x),R(p.y),R(ang,1),random.randint(0,3)))
                    else: cars.append((3,R(p.x),R(p.y),R(ang+90,1)))
                    d+=random.uniform(30,90)
        for i in range(0,len(S),7):
            x,y,nx,ny,_=S[i]; a=Sm[i]; ang=math.degrees(math.atan2(nx,-ny))
            if hasmed and mpp.contains(Point(x,y)): lights.append([R(x),R(y),R(ang,1),2])
        for i in range(0,len(S),2):
            x,y,nx,ny,_=S[i]; a=Sm[i]
            for sd,j in ((1,1),(-1,4)):
                if a[j+1]-a[j]>=3.5:
                    px,py=x+sd*(a[j]+1.8)*nx,y+sd*(a[j]+1.8)*ny
                    if wp.contains(Point(px,py)): tree(3,px,py,random.uniform(.75,.95))
    print('ext roads',len(segs),'carr ha',round(carr.area/1e4,1),'median ha',round(med.area/1e4,2),'walk ha',round(walk.area/1e4,1))
ext_roads()
old=json.load(open(OUT+'model.json'))
data=dict(origin=old['origin'],crs=old['crs'],sat=old['sat'],tiles=json.load(open('pdf2/tiles.json')),layers=layers,bld=bld,boxes=boxes,
  cars=[v for c in cars for v in c[1:]],trucks=[v for c in trucks for v in c[1:]],buses=[v for c in buses for v in c[1:]],
  graves=[v for c in graves for v in c[1:]],fences=fences,wires=wires,lights=lights,mk=mk,rails=rails,ramps=ramps,rpiers=rpiers,decks=decks,dcars=[v for c in dcars for v in c],
  trees=[[R(v) for t in T if t[0]==g for v in (t[1],t[2])] for g in (1,2,3)],tscale=[[R(t[3],2) for t in T if t[0]==g] for g in (1,2,3)],
  ranh=ranhs,stats=dict(plot=st['plot'],fac=st['gable']+st['multi'],gable=st['gable'],multi=st['multi'],tower=st['tower'],gfa=R(gfa/1e4)))
json.dump(data,open(OUT+'model.json','w'),separators=(',',':'))
print(st,'cars',len(cars),'trucks',len(trucks),'buses',len(buses),'trees',len(T),'graves',len(graves),'lights',len(lights),'mk',len(mk),data['stats'])
print(collections.Counter(b['t'] for b in boxes))
import os; print(os.path.getsize(OUT+'model.json'))
