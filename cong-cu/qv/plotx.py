import pickle,matplotlib,sys;matplotlib.use('Agg')
import matplotlib.pyplot as plt, itertools
from shapely.geometry import box,LineString
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(*map(float,sys.argv[1:5]))
f,ax=plt.subplots(figsize=(26,26))
cols=itertools.cycle(plt.cm.tab20.colors+plt.cm.Set1.colors)
cnt={}
for k,ls in D['L'].items():
    sel=[l for l in ls if LineString(l).intersects(B)] if True else []
    if not sel: continue
    c=next(cols); cnt[k]=len(sel)
    for l in sel:
        x,y=zip(*l); ax.plot(x,y,color=c,lw=.7)
    ax.plot([],[],color=c,lw=4,label=f'{k} ({len(sel)})')
for p,l,t in D['TX']:
    if B.contains(__import__('shapely').geometry.Point(p)) and len(t)<30: ax.text(*p,t,fontsize=6)
ax.set_xlim(B.bounds[0],B.bounds[2]);ax.set_ylim(B.bounds[1],B.bounds[3]);ax.set_aspect('equal');ax.legend(fontsize=8,ncol=3,loc='upper left');ax.grid(alpha=.3)
plt.savefig(sys.argv[5],dpi=60,bbox_inches='tight')
print(sorted(cnt.items(),key=lambda x:-x[1]))
