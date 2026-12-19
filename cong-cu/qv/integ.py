import json,pickle,sys,math
from shapely.geometry import Polygon,Point,LineString,MultiPolygon
from shapely.prepared import prep
from shapely.ops import unary_union
from shapely import affinity
NG=json.load(open('/tmp/claude-0/s/133469750996/scratchpad/qv/nutgiao.json'))
FP=pickle.load(open('/tmp/claude-0/s/133469750996/scratchpad/qv/nutgiao_fp.pkl','rb'))
ZONE=FP.buffer(110).buffer(-100)
FPG=unary_union([Polygon(list(zip(l['r'][0][::2],l['r'][0][1::2]))).buffer(0) for l in NG['layers']]).buffer(0.6)
pZ=prep(ZONE.buffer(3)); pG=prep(FPG)
def ring2poly(r):
    ex=list(zip(r[0][::2],r[0][1::2])); hs=[list(zip(h[::2],h[1::2])) for h in r[1:]]
    return Polygon(ex,hs).buffer(0)
def poly2rings(g):
    out=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.area<3: continue
        out.append([[round(v,1) for c in p.exterior.coords[:-1] for v in c]]+[[round(v,1) for c in h.coords[:-1] for v in c] for h in p.interiors])
    return out
def clip_layers(D):
    L=[]
    for l in D['layers']:
        g=ring2poly(l['r'])
        if l['g']!=3 and ZONE.contains(g.representative_point()): continue
        cut=ZONE.buffer(1) if l['g']==3 else FPG
        if not g.intersects(cut): L.append(l); continue
        for r in poly2rings(g.difference(cut)): L.append(dict(l,r=r))
    return L
def apply(D,tiles=None,tilesLo=None,keep_deck=lambda d:d[0][0]<-5000):
    D['layers']=clip_layers(D)+NG['layers']
    D['ramps']=NG['ramps']; D['rpiers']=NG['rpiers']
    D['decks']=[d for d in D.get('decks',[]) if keep_deck(d)]
    dc=D.get('dcars',[]); keep=[]
    for i in range(0,len(dc),4):
        if dc[i]<-5000: keep+=dc[i:i+4]
    D['dcars']=keep+NG['dcars']
    for k,st in (('cars',3),('trucks',4),('buses',4)):
        a=D.get(k,[]); b=[]
        for i in range(0,len(a),st):
            if not pZ.contains(Point(a[i],a[i+1])): b+=a[i:i+st]
        D[k]=b
    D['cars']+=NG['cars']
    D['lights']=[l for l in D.get('lights',[]) if not pZ.contains(Point(l[0],l[1]))]
    mk=[]
    for c in D.get('mk',[]):
        ls=LineString(list(zip(c[::2],c[1::2])))
        if not ls.intersects(ZONE): mk.append(c); continue
        r=ls.difference(ZONE.buffer(2))
        for s in getattr(r,'geoms',[r]):
            if s.geom_type=='LineString' and s.length>10: mk.append([round(v,1) for p in s.coords for v in p])
    D['mk']=mk
    for gi,T in enumerate(D['trees']):
        sc=D['tscale'][gi]; nt=[];ns=[]
        for j in range(len(sc)):
            x,y=T[j*2],T[j*2+1]
            if pZ.contains(Point(x,y)) or pG.contains(Point(x,y)): continue
            nt+=[x,y]; ns.append(sc[j])
        D['trees'][gi]=nt; D['tscale'][gi]=ns
    D['boxes']=[b for b in D.get('boxes',[]) if not pG.contains(Point(b['c'])) and (b['t']=='pylon' or not pZ.contains(Point(b['c'])))]
    if tiles is not None: D['tiles']=tiles
    if tilesLo is not None: D['tilesLo']=tilesLo
    return D
if __name__=='__main__':
    src,dst,tj=sys.argv[1:4]
    D=json.load(open(src))
    D=apply(D,json.load(open(tj)),json.load(open('/tmp/claude-0/s/133469750996/scratchpad/ge/out/base.json')))
    json.dump(D,open(dst,'w'),separators=(',',':'))
    print('ok',len(D['layers']),len(D['ramps']))
