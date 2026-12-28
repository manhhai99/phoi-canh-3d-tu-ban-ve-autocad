# Thay bố trí Cảng HKQT Gia Bình trong qhv bằng bố trí lấy từ mặt bằng quy hoạch 2050 (apt_new.json)
import sys,json,numpy as np
from shapely.geometry import Polygon,Point
mp,ap=sys.argv[1],sys.argv[2]
D=json.load(open(mp));N=json.load(open(ap))
Q=D['qhv'];qh=Q['qh']
air=Polygon(np.array(qh['apt'][0][0]).reshape(-1,2)).buffer(30)
qh['twy']=N['twy'];qh['apron']=N['apron'];qh['park']=N.get('park',[])
n0=len(Q['fac'])
Q['fac']=[f for f in Q['fac'] if not air.contains(Point(f[0],f[1]))]+N['fac']
Q['apt']={'rwy':N['rwy'],'planes':N['planes'],'tower':N['tower']}
json.dump(D,open(mp,'w'),separators=(',',':'))
print(mp,'fac',n0,'->',len(Q['fac']),'twy',len(N['twy']),'apron',len(N['apron']),'planes',len(N['planes']))
