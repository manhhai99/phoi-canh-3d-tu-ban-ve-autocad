def exec_profile(segs,lines,isH,tr,zfun,inside,sat,FIXU=None):
    carr=[];med=[];walk=[];recs=[]
    for sg in segs:
        n=max(2,int(sg.length//6)+1); S=[]
        fixed=FIXU is not None and sg.intersection(FIXU.buffer(1)).length>0.8*sg.length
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
            if fixed: S.append((p.x,p.y,nx,ny,[1.5,15.0,15.0,1.5,15.0,15.0])); continue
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

def ext_roads_ns():
    TLc=json.load(open('ns/tiles.json'))
    allc=[q for t in TLc for q in t['c']]
    xs=[q[0] for q in allc]; ys=[q[1] for q in allc]
    sat=box(min(xs),min(ys),max(xs),max(ys)).buffer(-250).intersection(box(-1e5,-1e5,XCUT,1e5))
    inside=unary_union(list(REG.values())).buffer(3)
    LN=[];CLs=[]
    ks=['L-Duong GT','--1-GT-phan cach','L-Bo lo','V_GT_long duong','Cay xanh cach ly']; hs=['L-Viahe 146','V_GT_He duong']
    for k in ks+hs:
        for p in D['L'].get(k,[]):
            if len(p)>1: LN.append((LineString(p),k in hs))
    for k in ('L-Timduong','V_GT_Tim duong'):
        for p in D['L'].get(k,[]):
            if len(p)>1: CLs.append(LineString(p))
    lines=[l for l,_ in LN]; isH=[h for _,h in LN]; tr=STRtree(lines)
    from shapely.ops import linemerge
    CLu=linemerge(unary_union(CLs))
    segs=[]
    for c in getattr(CLu,'geoms',[CLu]):
        x=c.intersection(sat).difference(inside)
        for sg in getattr(x,'geoms',[x]):
            if sg.geom_type=='LineString' and sg.length>40: segs.append(sg)
    # grade separation: expressway over QL38 at Pho Va
    X=Point(-7391,1703)
    near=[sg for sg in segs if sg.distance(X)<80]
    def dang(sg,p):
        d=sg.project(p); a=sg.interpolate(max(0,d-5)); b=sg.interpolate(min(sg.length,d+5))
        return abs(math.degrees(math.atan2(b.y-a.y,b.x-a.x)))%180
    EXW=[sg for sg in segs if sg.intersection(EXPU.buffer(1)).length>0.8*sg.length and sg.distance(X)<400]
    print('ext segs',len(segs),'near X',[(round(sg.length),round(dang(sg,X))) for sg in near],'expressway pieces',len(EXW))
    def zfun(p):
        for L in EXW:
            if L.distance(p)<1.0:
                d=p.distance(X)
                return 8.0 if d<110 else max(0.0,8.0*(1-(d-110)/260))
        return 0.0
    exec_profile(segs,lines,isH,tr,zfun,inside,sat,EXPU)
XCUT=-1900

ext_roads_ns()
