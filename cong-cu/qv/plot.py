import pickle,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon,MultiPolygon
D=pickle.load(open('qv/sdd.pkl','rb'))
f,ax=plt.subplots(figsize=(30,18))
import itertools
cols=itertools.cycle(plt.cm.tab20.colors)
def fill(g,c):
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type=='Polygon': ax.fill(*p.exterior.xy,color=c,alpha=.6,lw=0)
hs=sorted(D['H'],key=lambda k:-sum(g.area for g in D['H'][k]))[:24]
for k in hs:
    c=next(cols)
    for g in D['H'][k]: fill(g,c)
    ax.plot([],[],color=c,lw=8,label=k)
lc={'03.VD':'r','PA5-VD':'m','1-lonhduong':'k','duongquyhoach bo':'b','DUONG GT':'0.3','02.MN':'c','03':'orange','04':'y','Ranh-Giaodat':'lime','DUONGBAO':'g','0.Duong gom':'brown','1-TIMDUONG':'purple','L-Timduong':'purple','Center':'pink','duong dao':'navy'}
for k,c in lc.items():
    for l in D['L'].get(k,[]):
        x,y=zip(*l); ax.plot(x,y,color=c,lw=.6)
    ax.plot([],[],color=c,label='L '+k)
for l in D['LB']:
    if l['layer']=='Sdd': ax.text(*l['xy'],l['CN1'].strip(),fontsize=9,color='k')
ax.set_aspect('equal');ax.legend(fontsize=8,loc='upper left',ncol=2);ax.grid(alpha=.3)
plt.savefig('qv/plan.png',dpi=70,bbox_inches='tight')
