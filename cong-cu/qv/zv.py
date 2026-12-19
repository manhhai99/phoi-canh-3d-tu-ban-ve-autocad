import pickle,matplotlib,sys;matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from shapely.geometry import box,LineString,Point
D=pickle.load(open('qv/sdd.pkl','rb'))
x0,y0,x1,y1,gs=map(float,sys.argv[1:6]);B=box(x0,y0,x1,y1)
sc=36/max(x1-x0,y1-y0)
f,ax=plt.subplots(figsize=((x1-x0)*sc,(y1-y0)*sc))
for k,c,w in (('02.MN','b',.7),('03.VD','r',1.0)):
    for l in D['L'].get(k,[]):
        g=LineString(l)
        if g.intersects(B): x,y=zip(*l); ax.plot(x,y,color=c,lw=w)
for p,l,t in D['TX']:
    if B.contains(Point(p)) and (l in('DEFPOINTS','ly trinh bien bao')): ax.text(*p,t.strip(),fontsize=13,color="g",weight='bold')
ax.set_xticks(np.arange(x0,x1+1,gs));ax.set_yticks(np.arange(y0,y1+1,gs));ax.tick_params(labelsize=14);plt.xticks(rotation=90)
ax.grid(alpha=.5,lw=.5);ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_aspect('equal')
plt.savefig(sys.argv[6],dpi=48,bbox_inches='tight')
