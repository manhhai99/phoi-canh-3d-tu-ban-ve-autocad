import pickle,matplotlib,sys;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import box,LineString
D=pickle.load(open('qv/sdd.pkl','rb'))
B=box(-2400,0,-600,2300)
ks=sys.argv[1].split(',')
f,axs=plt.subplots(1,len(ks),figsize=(12*len(ks),14))
for ax,k in zip(axs,ks):
    for l in D['L'].get(k,[]):
        if LineString(l).intersects(B):
            x,y=zip(*l); ax.plot(x,y,lw=.6)
    ax.set_title(k,fontsize=30);ax.set_xlim(-2400,-600);ax.set_ylim(0,2300);ax.set_aspect('equal');ax.grid(alpha=.3)
plt.savefig(sys.argv[2],dpi=45,bbox_inches='tight')
