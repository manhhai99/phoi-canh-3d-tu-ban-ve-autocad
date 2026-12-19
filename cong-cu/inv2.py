import pickle
from shapely.geometry import Point
D1,D2=pickle.load(open('in/sdd.pkl','rb'))
for n,D in (('GD1',D1),('GD2',D2)):
    print('=====',n)
    for lb in D['LB']:
        nm=lb.get('Name','')
        hit=[k for k,v in D['H'].items() if any(g.contains(Point(lb['xy'])) for g in v)]
        print(nm, lb.get('AREA'),lb.get('TCTD'),lb.get('MD'),[round(c) for c in lb['xy']],hit)
    print('H layers:',{k:len(v) for k,v in D['H'].items()})
    print('P layers:',{k:len(v) for k,v in D['P'].items()})
    print('L layers:',{k:len(v) for k,v in D['L'].items()})
