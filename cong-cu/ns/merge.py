import json
from shapely.geometry import Polygon,box,Point
from shapely.prepared import prep
Q=json.load(open('/home/user/phoi-canh-kcn-que-vo/model.json')); N=json.load(open('ns/model_noimp.json'))
XC=-1900; KEEP=prep(box(XC,-1e5,1e5,1e5)); ok=lambda x,y: KEEP.contains(Point(x,y))
RM={1:4,2:5,3:3}
def polys(g): g=g.buffer(0); return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1]
def rings(p): return [[round(v,1) for x,y in p.exterior.coords[:-1] for v in (x,y)]]+[[round(v,1) for x,y in h.coords[:-1] for v in (x,y)] for h in p.interiors]
layers=[]
for L in Q['layers']:
    if L['g']!=3: layers.append(L); continue
    sh=[[(r[i],r[i+1]) for i in range(0,len(r),2)] for r in L['r']]
    p=Polygon(sh[0],sh[1:]).buffer(0).intersection(box(XC,-1e5,1e5,1e5))
    for q in polys(p): layers.append(dict(g=3,k=L['k'],h=L['h'],r=rings(q)))
for L in N['layers']: layers.append(dict(L,g=RM[L['g']]))
def flat(a,n,f): return [v for i in range(0,len(a),n) if f(a[i:i+n]) for v in a[i:i+n]]
decks=[]
for dk in Q['decks']:
    cur=[]
    for q in dk:
        if ok(q[0],q[1]): cur.append(q)
        else:
            if len(cur)>1: decks.append(cur)
            cur=[]
    if len(cur)>1: decks.append(cur)
decks+=N['decks']
def clipline(c):
    out=[];cur=[]
    for i in range(0,len(c),2):
        if ok(c[i],c[i+1]): cur+=c[i:i+2]
        else:
            if len(cur)>=4: out.append(cur)
            cur=[]
    if len(cur)>=4: out.append(cur)
    return out
trees=[];tsc=[]
for i in range(3):
    t=Q['trees'][i]; s=Q['tscale'][i]
    if i==2:
        idx=[k for k in range(len(s)) if ok(t[2*k],t[2*k+1])]
        t=[v for k in idx for v in (t[2*k],t[2*k+1])]; s=[s[k] for k in idx]
        t=t+N['trees'][2]; s=s+N['tscale'][2]
    trees.append(t); tsc.append(s)
trees+= [N['trees'][0],N['trees'][1]]; tsc+=[N['tscale'][0],N['tscale'][1]]
D=dict(origin=Q['origin'],crs=Q['crs'],tiles=json.load(open('ns/mtiles.json')),layers=layers,
 bld=Q['bld']+[dict(b,g=RM[b['g']]) for b in N['bld']],
 boxes=Q['boxes']+[dict(b,g=RM[b['g']]) for b in N['boxes']],
 cars=flat(Q['cars'],3,lambda c:ok(c[0],c[1]))+N['cars'],
 trucks=flat(Q['trucks'],4,lambda c:ok(c[0],c[1]))+N['trucks'],
 buses=flat(Q['buses'],4,lambda c:ok(c[0],c[1]))+N['buses'],
 graves=Q['graves']+N['graves'],fences=Q['fences']+N['fences'],wires=Q['wires']+N['wires'],
 lights=[l for l in Q['lights'] if ok(l[0],l[1])]+N['lights'],
 mk=[p for c in Q['mk'] for p in clipline(c)]+N['mk'],
 rails=[p for c in Q['rails'] for p in clipline(c)]+N['rails'],
 ramps=Q['ramps']+N['ramps'],rpiers=Q['rpiers']+N['rpiers'],decks=decks,
 dcars=flat(Q['dcars'],4,lambda c:ok(c[0],c[1]))+N['dcars'],
 trees=trees,tscale=tsc,ranh=Q['ranh']+[dict(r,g=RM[r['g']]) for r in N['ranh']],
 stats={k:round(Q['stats'][k]+N['stats'][k],1) if k=='gfa' else Q['stats'][k]+N['stats'][k] for k in Q['stats']})
D['sat']=D['tiles'][0]['c']
json.dump(D,open('/home/user/phoi-canh-vung-kcn/model.json','w'),separators=(',',':'))
import os; print(D['stats'],os.path.getsize('/home/user/phoi-canh-vung-kcn/model.json'),len(D['layers']),len(D['boxes']))
