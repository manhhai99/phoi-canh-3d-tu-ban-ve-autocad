# Dựng lại nhà xưởng theo hiện trạng (footprint OSM/Google Open Buildings qua Overture + bổ sung vẽ tay trên ảnh GE),
# màu mái lấy từ ảnh, bỏ nhà giả lập & lớp nền giả lập trong lô đã xây, thêm cây theo vùng cây trên ảnh + viền lô.
# Dùng: python3 nx_thuc.py <model.json> <foot.pkl> <mos.png> <gmap json, vd '{"4":4,"6":6,"7":7}'>
import json,pickle,sys,numpy as np,cv2
from shapely.geometry import Polygon,Point,MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import STRtree
mp,fp,mos,gm=sys.argv[1:5];GM={int(k):v for k,v in json.loads(gm).items()}
D=json.load(open(mp));FT=pickle.load(open(fp,'rb'));M=cv2.imread(mos);MX0,MY1=-8600,5700
def poly(r):return Polygon(np.array(r).reshape(-1,2)).buffer(0)
rng=np.random.default_rng(5)
NB=[];BLD=[]
for gs,gd in GM.items():
    F=[f for f in FT if f['g']==gs]
    for f in F:
        g=f['geom'].buffer(0)
        if isinstance(g,MultiPolygon):g=max(g.geoms,key=lambda q:q.area)
        f['geom']=g.simplify(0.8)
    F.sort(key=lambda f:-f['geom'].area);keep=[]
    for f in F:
        if f['geom'].area<120:continue
        ov=sum(f['geom'].intersection(k['geom']).area for k in keep if k['geom'].intersects(f['geom']))
        if ov>0.6*f['geom'].area:continue
        if ov>0:
            for k in keep:
                if k['geom'].intersects(f['geom']):f['geom']=f['geom'].difference(k['geom'].buffer(0.5))
            g=f['geom'];g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g
            if g.area<120:continue
            f['geom']=g
        keep.append(f)
    U=unary_union([k['geom'] for k in keep]);Up=prep(U.buffer(3))
    RG=unary_union([poly(R['r']) for R in D['ranh'] if R['g']==gd])
    # lô đã xây: yard chứa nhà thật >800 m2
    yards=[(i,poly(L['r'][0])) for i,L in enumerate(D['layers']) if L['g']==gd and L['k']=='yard']
    built=[]
    for i,y in yards:
        a=y.intersection(U).area
        if a>800 or a>0.15*y.area:built.append(y)
    BU=unary_union(built+[k['geom'].buffer(6) for k in keep]);BUp=prep(BU)
    # bỏ hộp giả lập
    def boxpoly(b):
        from shapely.geometry import box as bx;from shapely import affinity
        return affinity.rotate(bx(b['c'][0]-b['l']/2,b['c'][1]-b['w']/2,b['c'][0]+b['l']/2,b['c'][1]+b['w']/2),-b['a'],origin=tuple(b['c']))
    n0=len(D['boxes']);D['boxes']=[b for b in D['boxes'] if not(b.get('g')==gd and (BUp.contains(Point(b['c'])) or Up.intersects(boxpoly(b))))]
    n1=len(D['bld']);D['bld']=[b for b in D['bld'] if not(b['g']==gd and BUp.intersects(poly(b['r'][0]).centroid))]
    # bỏ lớp nền giả lập trong lô đã xây (lộ ảnh thật)
    IN={'yard','park','park0','walk','grass','plaza','conc','turf','belt','solar','gravel','util','flat'}
    BB=unary_union(built).buffer(1.5) if built else None
    nl=len(D['layers'])
    if BB is not None:
        BBp=prep(BB);nl2=[]
        def full(L):
            rr=[np.array(r).reshape(-1,2) for r in L['r']];return Polygon(rr[0],[h for h in rr[1:]]).buffer(0)
        for L in D['layers']:
            if L['g']==gd and L['k'] in IN:
                p=full(L)
                if BBp.intersects(p):
                    q=p.difference(BB)
                    for part in (q.geoms if hasattr(q,'geoms') else [q]):
                        if part.is_empty or part.area<30 or part.geom_type!='Polygon':continue
                        part=part.simplify(0.3)
                        rings=[[round(v,1) for xy in list(part.exterior.coords)[:-1] for v in xy]]+[[round(v,1) for xy in list(h.coords)[:-1] for v in xy] for h in part.interiors]
                        L2=dict(L);L2['r']=rings;nl2.append(L2)
                    continue
            nl2.append(L)
        D['layers']=nl2
    # nhà thật
    for k in keep:
        g=k['geom'];c=g.minimum_rotated_rectangle;xy=np.array(c.exterior.coords);e=sorted([np.hypot(*(xy[1]-xy[0])),np.hypot(*(xy[2]-xy[1]))])
        h=k.get('h')
        if not h and k.get('nf'):h=3.6*k['nf']
        if not h:
            a=g.area;h=5 if e[0]<12 else 7 if a<600 else 9 if a<2500 else 11 if a<8000 else 13
            h*=0.9+0.2*rng.random()
        # màu mái từ ảnh
        er=g.buffer(-2) if g.area>200 else g
        if er.is_empty:er=g
        er=max(er.geoms,key=lambda q:q.area) if hasattr(er,'geoms') else er
        pts=np.array([[x-MX0,MY1-y] for x,y in er.exterior.coords],np.int32);x0,y0=pts.min(0);x1,y1=pts.max(0)
        sub=M[y0:y1+1,x0:x1+1];mk=np.zeros(sub.shape[:2],np.uint8);cv2.fillPoly(mk,[pts-[x0,y0]],1)
        px=sub[mk>0].reshape(-1,3) if mk.sum()>5 else np.array([[200,200,200]])
        col=np.median(px,0)[::-1];col=np.clip(col*1.0,0,255).astype(int)
        r=[round(v,1) for x,y in list(g.exterior.coords)[:-1] for v in (x,y)]
        BLD.append(dict(r=[r],h=round(float(h),1),t='ind',g=gd,rc='#%02x%02x%02x'%tuple(col),real=1))
    # cây theo ảnh: vùng xanh trong lô đã xây + viền lô
    if BB is not None:
        x0,y0,x1,y1=[int(v) for v in BB.bounds];sub=M[MY1-y1:MY1-y0,x0-MX0:x1-MX0]
        hsv=cv2.cvtColor(cv2.GaussianBlur(sub,(5,5),0),cv2.COLOR_BGR2HSV)
        veg=((hsv[...,0]>28)&(hsv[...,0]<95)&(hsv[...,1]>55)&(hsv[...,2]<170)&(hsv[...,2]>35)).astype(np.uint8)
        veg=cv2.morphologyEx(veg,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        NOT=prep(U.buffer(2.5));T=[];S=[]
        for yy in np.arange(y0+3,y1,6.0):
            for xx in np.arange(x0+3,x1,6.0):
                X=xx+rng.uniform(-2,2);Y=yy+rng.uniform(-2,2);i,j=int(y1-Y),int(X-x0)
                if 0<=i<veg.shape[0] and 0<=j<veg.shape[1] and veg[i,j] and BBp.contains(Point(X,Y)) and not NOT.contains(Point(X,Y)):
                    T+=[round(X,1),round(Y,1)];S.append(round(0.75+0.4*rng.random(),2))
        nv=len(S)
        # hàng cây viền lô (lùi 3 m), tránh nhà
        for y in built:
            ring=y.buffer(-3).exterior if not y.buffer(-3).is_empty and hasattr(y.buffer(-3),'exterior') else None
            if ring is None:continue
            L=ring.length
            for d in np.arange(0,L,8.0):
                p=ring.interpolate(d)
                if not NOT.contains(p):T+=[round(p.x,1),round(p.y,1)];S.append(round(0.8+0.3*rng.random(),2))
        NB.append((T,S));print('cây',gd,nv,len(S)-nv)
    print('g',gd,'nhà thật',len(keep),'lô xây',len(built),'bỏ hộp',n0-len(D['boxes']),'bỏ pod',n1-len(D['bld']),'bỏ lớp',nl-len(D['layers']))
# bỏ cây/xe/đèn cũ nằm trong nhà thật hoặc trong lô đã xây (cây)
ALL=unary_union([poly(b['r'][0]) for b in BLD]);Ap=prep(ALL.buffer(1.5))
built_all=prep(unary_union([poly(L['r'][0]) for L in []]) ) if False else None
nt=0
for i,T in enumerate(D['trees']):
    T2,S2=[],[]
    for k in range(len(T)//2):
        p=Point(T[2*k],T[2*k+1])
        if Ap.contains(p):nt+=1;continue
        T2+=[T[2*k],T[2*k+1]];S2.append(D['tscale'][i][k])
    D['trees'][i]=T2;D['tscale'][i]=S2
for T,S in NB:D['trees'].append(T);D['tscale'].append(S)
def filt(arr,st):
    out=[]
    for k in range(0,len(arr),st):
        if not Ap.contains(Point(arr[k],arr[k+1])):out+=arr[k:k+st]
    return out
D['cars']=filt(D['cars'],3);D['trucks']=filt(D['trucks'],4);D['buses']=filt(D.get('buses',[]),4)
D['lights']=[l for l in D['lights'] if not Ap.contains(Point(l[0],l[1]))]
D['bld']+=BLD
st=D['stats'];st['fac']=sum(1 for b in D['bld'] if b.get('real'))+sum(1 for b in D['boxes'] if b['t'] in('gable','multi','wh'))
json.dump(D,open(mp,'w'),separators=(',',':'));print('bỏ cây trong nhà',nt,'tổng nhà thật',len(BLD))
