import os,sys
os.chdir('/tmp/claude-0/s/133469750996/scratchpad')
exec(open('ns/head.py').read())
random.seed(41); REG={}
D=pickle.load(open('ns/sdd.pkl','rb'))
U1=lambda ks: unary_union([g for k in ks for g in D['H'].get(k,[])])
def lotparams(D,lot,kind):
    best=None
    for lb in D['LB']:
        if lot.contains(Point(lb['xy'])): best=lb; break
    if best is None:
        c=lot.centroid
        cand=[lb for lb in D['LB'] if (kind=='svc')==lb.get('Name','').upper().startswith('HCDV')]
        if cand: best=min(cand,key=lambda lb:c.distance(Point(lb['xy'])))
    return dict(name=best.get('Name','') if best else '',tctd=int(num(best.get('TCTD'),7)) if best else 7,md=num(best.get('MD'),70)/100 if best else .7)
# ---- phases: g=1 KCN Nam Son-Hap Linh (existing), g=2 KCN NSHL mo rong
R2=max(D['P']['V_Ranh gioi QH'],key=lambda p:p.area)
IND=U1(['HT- DAT CN HIEN TRANG']); SVC=U1(['Dat dich vụ']); GRN=U1(['CXCl','cxtt','H_Đất cây xanh cách ly','Cay xanh cach ly'])
def _fill(g): return unary_union([Polygon(q.exterior) for q in polys(g)])
GRN=unary_union([GRN,_fill(U1(['cxtt']))])
WAT=U1(['HL12','-h NUOC']); KT=U1(['QHDH_DAT_HTKT_Hatangkhac']); PK=U1(['QHCT Bai Xe']); AN=U1(['V_QHPK_QHDD_ An ninh']); QP=U1(['hack.Quoc Phong'])
from shapely.ops import linemerge
_G=unary_union(D['H']['H_Đất cây xanh cách ly']).buffer(1)
_CL=linemerge(unary_union([LineString(q) for k in ('L-Timduong','V_GT_Tim duong') for q in D['L'][k] if len(q)>1]))
EXPL=[]
for c in _CL.geoms:
    x0_,y0_,x1_,y1_=c.bounds
    if c.length>150 and c.intersection(_G).length/c.length>0.95 and y1_>1250 and (x1_-x0_)>(y1_-y0_): EXPL.append(c)
EXPU=unary_union(EXPL); CORR=EXPU.buffer(17,cap_style=2)
print('expressway hidden centerline m',round(EXPU.length))
GRN=GRN.difference(CORR)
ALL=unary_union([IND,SVC,GRN,WAT,KT,PK,AN,QP])
M2=R2.buffer(8)
def ph(geom,g):
    out=[]
    for p in polys(geom):
        in2=M2.contains(p.representative_point())
        if (g==2)==in2: out.append(p)
    return unary_union(out) if out else Polygon()
for g in (1,2):
    lots_all=ph(ALL,g)
    lots_all=unary_union([p for p in polys(lots_all) if p.area>300])
    if g==2: ranh=R2
    else:
        core=ph(unary_union([IND,SVC,KT,PK,QP,WAT,U1(['cxtt','CXCl'])]),1)
        ranh=core.buffer(40,join_style=2).buffer(-40,join_style=2)
        ranh=max(polys(ranh),key=lambda p:p.area)
    for p in polys(ranh): ranhs.append(dict(g=g,r=rings(p)[0]))
    region=unary_union([ranh,lots_all.buffer(22,join_style=2).buffer(-22,join_style=2)])
    region=unary_union([p for p in polys(region) if p.area>50000])
    cor=region.difference(lots_all)
    if g==2: cor=cor.difference(ph(ALL,1).buffer(1))
    REG[g]=unary_union([region,lots_all])
    E=['L-Duong GT','--1-GT-phan cach','L-Bo lo'] if g==1 else ['V_GT_long duong']
    roads(g,D,region,cor,E)
    ind=ph(IND,g); svc=ph(SVC,g); grn=ph(GRN,g); wat=ph(WAT,g); kt=ph(KT,g); pk=ph(PK,g); an=ph(AN,g); qp=ph(QP,g)
    special=[]
    ktp=sorted(polys(kt),key=lambda p:-p.area)
    if g==1:
        kt_lot(g,ktp[0],'both'); substation(g,ktp[1]); special+=ktp[:2]
        for p in ktp[2:]: lot_base(g,p,'conc',belt=3,trees=6)
        for p in polys(qp):
            lot_base(g,p,'grass',belt=6,trees=8); scatter(g,p.buffer(-10),12,4,(.85,1.3))
        special.append(qp)
    else:
        for i,p in enumerate(ktp): kt_lot(g,p,'wwtp' if i==0 else 'admin')
        special+=ktp
        for p in polys(an): security(g,p)
        special.append(an)
    for p in polys(pk):
        if p.area>3000: parklot(g,p)
        else: lot_base(g,p,'park0',belt=3,trees=6)
    special.append(pk)
    # concentrated green (cxtt) -> lake parks for big ones
    cx=ph(_fill(U1(['cxtt'])),g)
    for p in polys(cx):
        if p.area>25000: lake_park(g,p); special.append(p)
    spec=unary_union(special)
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
            for k_,b in enumerate(pack(q.buffer(-5),24,54,34)):
                bc=b.centroid; rb=rotate(bc,-ang,origin=c)
                fl=P['tctd'] if k_%3==0 else max(9,P['tctd']-random.choice([0,3,6]))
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
    print('phase',g,'ind ha',round(ind.area/1e4,1),'svc ha',round(svc.area/1e4,1),'plots',st['plot'])
exec(open('ns/ext_ns.py').read())
if not os.environ.get('NOIMP'): exec(open('ns/imp_qv.py').read())
TL=json.load(open('ns/tiles.json'))
data=dict(origin=[411180,2336910],crs='VN-2000 TM-3 107°00′',tiles=TL,sat=TL[0]['c'],layers=layers,bld=bld,boxes=boxes,
  cars=[v for c in cars for v in c[1:]],trucks=[v for c in trucks for v in c[1:]],buses=[v for c in buses for v in c[1:]],
  graves=[v for c in graves for v in c[1:]],fences=fences,wires=wires,lights=lights,mk=mk,rails=rails,ramps=ramps,rpiers=rpiers,decks=decks,dcars=[v for c in dcars for v in c],
  trees=[[R(v) for t in T if t[0]==g for v in (t[1],t[2])] for g in (1,2,3)],tscale=[[R(t[3],2) for t in T if t[0]==g] for g in (1,2,3)],
  ranh=ranhs,stats=dict(plot=st['plot'],fac=st['gable']+st['multi'],gable=st['gable'],multi=st['multi'],tower=st['tower'],gfa=R(gfa/1e4)))
OUTF=('ns/model_noimp.json' if os.environ.get('NOIMP') else OUT+'model.json'); OUT='' if os.environ.get('NOIMP') else OUT
json.dump(data,open(OUTF,'w'),separators=(',',':'))
print(st,'cars',len(cars),'trucks',len(trucks),'trees',len(T),'lights',len(lights),data['stats'])
print(collections.Counter(b['t'] for b in boxes)); print(os.path.getsize(OUTF))
