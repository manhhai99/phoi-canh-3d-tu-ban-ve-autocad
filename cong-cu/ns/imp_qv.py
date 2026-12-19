# import the NW interchange + expressway pieces (ext group) from the Que Vo model for x>=XCUT
Q=json.load(open('/home/user/phoi-canh-kcn-que-vo/model.json'))
TLc=json.load(open('ns/tiles.json')); xs_=[q[0] for t in TLc for q in t['c']]; ys_=[q[1] for t in TLc for q in t['c']]
CLIP=box(XCUT,min(ys_)+250,max(xs_)-250,max(ys_)-250)
def ring2poly(rr):
    sh=[[(r[i],r[i+1]) for i in range(0,len(r),2)] for r in rr]
    return Polygon(sh[0],sh[1:]).buffer(0)
roadQ=[];medQ=[]
for L in Q['layers']:
    if L['g']!=3: continue
    p=ring2poly(L['r']).intersection(CLIP)
    if p.is_empty: continue
    for q in polys(p):
        layers.append(dict(g=3,k=L['k'],h=L['h'],r=rings(q)))
        if L['k']=='road': roadQ.append(q)
        if L['k']=='median': medQ.append(q)
RQ=prep(unary_union(roadQ).buffer(0.5)) ; MQ=prep(unary_union(medQ).buffer(0.5))
inC=prep(CLIP)
for dk in Q['decks']:
    cur=[]
    for q in dk:
        if inC.contains(Point(q[0],q[1])): cur.append(q)
        else:
            if len(cur)>1: decks.append(cur)
            cur=[]
    if len(cur)>1: decks.append(cur)
for r in Q['ramps']:
    if inC.contains(Point(r[0],r[1])): ramps.append(r)
rpiers.extend([p for p in Q['rpiers'] if inC.contains(Point(p[0],p[1]))])
for i in range(0,len(Q['dcars']),4):
    c=Q['dcars'][i:i+4]
    if inC.contains(Point(c[0],c[1])): dcars.append(c)
for i in range(0,len(Q['cars']),3):
    c=Q['cars'][i:i+3]
    if inC.contains(Point(c[0],c[1])) and RQ.contains(Point(c[0],c[1])): cars.append((3,*c))
for i in range(0,len(Q['trucks']),4):
    c=Q['trucks'][i:i+4]
    if inC.contains(Point(c[0],c[1])) and RQ.contains(Point(c[0],c[1])): trucks.append((3,*c))
for l in Q['lights']:
    if inC.contains(Point(l[0],l[1])) and MQ.contains(Point(l[0],l[1])): lights.append(l)
for c in Q['mk']:
    pts=[(c[i],c[i+1]) for i in range(0,len(c),2)]
    if all(inC.contains(Point(p)) and RQ.contains(Point(p)) for p in pts[::3]): mk.append(c)
t3=Q['trees'][2]; s3=Q['tscale'][2]
for i in range(len(s3)):
    x,y=t3[2*i],t3[2*i+1]
    if inC.contains(Point(x,y)): T.append((3,x,y,s3[i]))
print('imported QV interchange: decks',len(decks),'ramps',len(ramps))
