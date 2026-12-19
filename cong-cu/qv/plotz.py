import pickle,matplotlib,sys;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import box,LineString
D=pickle.load(open('qv/sdd.pkl','rb'))
x0,y0,x1,y1=map(float,sys.argv[1:5]);B=box(x0,y0,x1,y1)
f,ax=plt.subplots(figsize=(22,22*(y1-y0)/(x1-x0)))
for k,c,w in (('LINE','0.75',.4),('02.MN','b',1.2),('03.VD','r',1.2),('PA5-VD','m',1.5),('A-HE','g',1),('L-Viahe 146','g',1),('0.Duong gom','orange',1.2),('0. DPC','c',1.2),('DUONGBAO','olive',1)):
    for i,l in enumerate(D['L'].get(k,[])):
        g=LineString(l)
        if g.intersects(B):
            x,y=zip(*l); ax.plot(x,y,color=c,lw=w)
            if k=='03.VD': p=g.interpolate(.5,normalized=True); ax.text(p.x,p.y,str(i),color='r',fontsize=8)
    ax.plot([],[],color=c,label=k)
ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_aspect('equal');ax.legend()
plt.savefig(sys.argv[5],dpi=60,bbox_inches='tight')
