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
OUT='/home/user/phoi-canh-kcn-nam-son-hap-linh/'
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
    for k in ('HTKT_GT_Timduong','V_GT_Tim duong','L-Timduong'):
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

