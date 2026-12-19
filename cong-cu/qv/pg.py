import pickle,numpy as np
from shapely.geometry import LineString,box
from shapely.ops import unary_union,polygonize
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-2450,-60,-650,2150)
L=[LineString(l) for l in D['L'].get('03.VD',[]) if len(l)>1]
L=[l for l in L if l.intersects(B)]
U=unary_union(L+[B.exterior])
F=[f for f in polygonize(U) if f.area>5]
print('faces',len(F))
W=[2*f.area/f.length for f in F]
pickle.dump(F,open('qv/faces.pkl','wb'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(30,34))
for g,w in zip(F,W):
    x,y=g.exterior.xy; ax.fill(x,y,color=plt.cm.turbo(min(w/30,1)),alpha=.8,lw=.2,ec='k')
    if g.area>200: c=g.representative_point(); ax.text(c.x,c.y,f'{w:.0f}',fontsize=6)
ax.set_aspect('equal');plt.savefig('qv/pg.png',dpi=40,bbox_inches='tight')
