import os,sys
os.chdir('/tmp/claude-0/s/133469750996/scratchpad')
exec(open('ns/head.py').read().replace("OUT='/home/user/phoi-canh-kcn-nam-son-hap-linh/'","OUT='/home/user/phoi-canh-kcn-que-vo-qvmr/'"))
random.seed(53); REG={}
D=pickle.load(open('qv/sdd.pkl','rb'))
D['L']['L-Timduong']=sum([D['L'].get(k,[]) for k in ('1-TIMDUONG','L-Timduong','TIMDUONG','05 QHSDD DC 200521-sua toa do$0$L-Timduong')],[])
D['LB']=[dict(xy=l['xy'],Name=l['CN1'].strip().upper(),TCTD=l['2,5'].split('-')[-1],MD=l['65']) for l in D['LB'] if l['layer']=='Sdd']
U1=lambda ks: unary_union([g.buffer(0) for k in ks for g in D['H'].get(k,[])])
def lotparams(D,lot,kind):
    best=None
    for lb in D['LB']:
        if lot.contains(Point(lb['xy'])): best=lb; break
    return dict(name=best['Name'] if best else '',tctd=int(num(best.get('TCTD'),5)) if best else 5,md=num(best.get('MD'),65)/100 if best else .65)
IND=U1(['H-Nhamay-Kho']); SVC=U1(['2.hatch dich vu','H_Đất công cộng đô thị'])
GRN=U1(['H-CX','H_Đất cây xanh cách ly']); WAT=U1(['nuoc','H-Mặt nước','SUOI','@Htr-Matnuoc-Hatch','HACTH SONG HO'])
KT=U1(['H-HTKT']); PK=U1(['dat bai xe'])
IND=IND.difference(unary_union([SVC,KT,PK]))
GRN=GRN.difference(unary_union([IND,SVC,KT,PK]))
def side(p): return 1 if p.representative_point().x<-3240 else 2
def ph(geom,g):
    out=[p for p in polys(geom) if side(p)==g]
    return unary_union(out) if out else Polygon()
ALLC=unary_union([IND,SVC,KT,PK])
for g in (1,2):
    core=ph(ALLC,g)
    ranh=core.buffer(45,join_style=2).buffer(-45,join_style=2)
    ranh=max(polys(ranh),key=lambda p:p.area)
    R_=ranh.buffer(20)
    sel=lambda geom: unary_union([p for p in polys(geom) if side(p)==g and R_.contains(p.representative_point())]) if not geom.is_empty else Polygon()
    ind=sel(IND); svc=sel(SVC); grn=sel(GRN); wat=sel(WAT); kt=sel(KT); pk=sel(PK)
    lots_all=unary_union([ind,svc,grn,wat,kt,pk]); lots_all=unary_union([p for p in polys(lots_all) if p.area>300])
    ranh=unary_union([ranh,lots_all]).buffer(5,join_style=2).buffer(-5,join_style=2); ranh=max(polys(ranh),key=lambda p:p.area)
    for p in polys(ranh): ranhs.append(dict(g=g,r=rings(p)[0]))
    region=ranh
    cor=region.difference(lots_all)
    if g==2: cor=cor.difference(REG[1].buffer(1))
    REG[g]=unary_union([region,lots_all])
    E=['1-lonhduong','DUONG GT'] if g==1 else ['L-Viahe 146','A-HE','DUONG GT','1-lonhduong']
    roads(g,D,region,cor,E)
    special=[]
    ktp=sorted(polys(kt),key=lambda p:-p.area)
    if g==2:
        if ktp: kt_lot(g,ktp[0],'both'); special.append(ktp[0])
        if len(ktp)>1: substation(g,ktp[1]); special.append(ktp[1])
        for p in ktp[2:]: lot_base(g,p,'conc',belt=3,trees=6); special.append(p)
    else:
        for i,p in enumerate(ktp): kt_lot(g,p,'wwtp' if i==0 else 'admin'); special.append(p)
    for p in polys(pk):
        if p.area>3000: parklot(g,p)
        else: lot_base(g,p,'park0',belt=3,trees=6)
        special.append(p)
    for p in polys(grn):
        if p.area>30000 and 4*math.pi*p.area/p.length**2>0.3: lake_park(g,p); special.append(p)
    spec=unary_union(special) if special else Polygon()
    addL(g,'water',wat.difference(spec),0.42)
    gen_green=grn.difference(spec); addL(g,'belt',gen_green,0.55); scatter(g,gen_green,7,2)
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
        P=lotparams(D,lot,'svc'); P['tctd']=max(P['tctd'],9)
        addL(g,'plaza',lot,0.5)
        edge=lot.difference(lot.buffer(-8)); addL(g,'grass',edge,0.56)
        inner=lot.buffer(-4)
        if inner.geom_type=='Polygon': treeline(g,inner.exterior,7.5)
        pod=lot.buffer(-14,join_style=2)
        while pod.area>0.45*lot.area*0.9 and not pod.is_empty: pod=pod.buffer(-2,join_style=2)
        for q in polys(pod):
            if q.area<900 or q.buffer(-5).is_empty: continue
            bld.append(dict(g=g,t='pod',h=round(3*4.2,1),r=rings(q.simplify(0.5)))); gfa+=q.area*3
            ang=axis(q); c=q.centroid; F=Frame(ang,c)
            for k_,b in enumerate(pack(q.buffer(-5),24,54,34)):
                bc=b.centroid; rb=rotate(bc,-ang,origin=c)
                fl=P['tctd'] if k_%3==0 else max(7,P['tctd']-random.choice([0,2,4]))
                addbox(g,F,'tower',rb.x,rb.y,54,24,fl*3.6); gfa+=54*24*(fl-3); st['tower']+=1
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
    print('phase',g,'ranh ha',round(ranh.area/1e4,1),'ind ha',round(ind.area/1e4,1),'svc ha',round(svc.area/1e4,1),'grn',round(grn.area/1e4,1),'kt',[round(p.area/1e4,2) for p in ktp],'plots',st['plot'])
data=dict(origin=[411180,2336910],crs='VN-2000 TM-3 107°00′ (chuyển từ 105°30′)',tiles=[],sat=[[0,0]]*4,layers=layers,bld=bld,boxes=boxes,
  cars=[v for c in cars for v in c[1:]],trucks=[v for c in trucks for v in c[1:]],buses=[v for c in buses for v in c[1:]],
  graves=[v for c in graves for v in c[1:]],fences=fences,wires=wires,lights=lights,mk=mk,rails=rails,ramps=[],rpiers=[],decks=[],dcars=[],
  trees=[[R(v) for t in T if t[0]==g for v in (t[1],t[2])] for g in (1,2,3)],tscale=[[R(t[3],2) for t in T if t[0]==g] for g in (1,2,3)],
  ranh=ranhs,stats=dict(plot=st['plot'],fac=st['gable']+st['multi'],gable=st['gable'],multi=st['multi'],tower=st['tower'],gfa=R(gfa/1e4)))
json.dump(data,open('qv/model_qv_raw.json','w'),separators=(',',':'))
print(st,'cars',len(cars),'trees',len(T),data['stats'])
