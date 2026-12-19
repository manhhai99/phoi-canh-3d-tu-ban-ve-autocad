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
