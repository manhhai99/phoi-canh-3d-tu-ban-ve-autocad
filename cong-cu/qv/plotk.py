import pickle,matplotlib,sys;matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=pickle.load(open('qv/sdd.pkl','rb'))
groups=[('1-TIMDUONG','r',1.2),('L-Timduong','m',1.2),('TIMDUONG','orange',1.2),('Center','pink',1),('05 QHSDD DC 200521-sua toa do$0$L-Timduong','y',1.2),
 ('DUONG GT','0.3',.5),('1-lonhduong','b',.6),('VI HE','g',.4),('L-Viahe 146','c',.5),('A-HE','olive',.5),('CHIALO','0.6',.4),('L-Chialo 136','purple',.4),('duongquyhoach bo','navy',.6),('0.Duong gom','brown',.8),('duong dao','k',.5)]
f,ax=plt.subplots(figsize=(36,26))
for k,c,w in groups:
    for l in D['L'].get(k,[]):
        x,y=zip(*l); ax.plot(x,y,color=c,lw=w)
    ax.plot([],[],color=c,lw=4,label=f"{k} {len(D['L'].get(k,[]))}")
ax.set_xlim(-6000,-1100);ax.set_ylim(1300,5400);ax.set_aspect('equal');ax.legend(fontsize=14);ax.grid(alpha=.3)
plt.savefig('qv/roads.png',dpi=40,bbox_inches='tight')
