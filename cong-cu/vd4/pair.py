import pickle,numpy as np,cv2
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
G=pickle.load(open('vd4.pkl','rb'))
X0,Y0,X1,Y1=-2700,400,-500,2400
def inb(v):return ((v[:,0]>X0)&(v[:,0]<X1)&(v[:,1]>Y0)&(v[:,1]<Y1)).any()
E=[];
for (L,t),V in G.items():
    if L=='03.VD':E+=[v for v in V if inb(v) and len(v)>1]
MK=[]
for (L,t),V in G.items():
    if L in('Vach3.1a','Vach 2.1','Vach3.3','Vach3.1','vạch 3.2','09.Vach son'):MK+=[LineString(v) for v in V if inb(v) and len(v)>1]
EL=[LineString(v) for v in E];tE=STRtree(EL);tM=STRtree(MK)
print(len(E),len(MK))
out=[]
for i,l in enumerate(EL):
    n=max(2,int(l.length/3))
    for k in range(n+1):
        s=k*l.length/n;p=l.interpolate(s);q=l.interpolate(min(l.length,s+1));q0=l.interpolate(max(0,s-1))
        d=np.array([q.x-q0.x,q.y-q0.y]);nd_=np.linalg.norm(d)
        if nd_<1e-6:continue
        d/=nd_;nrm=np.array([-d[1],d[0]])
        for sg in(1,-1):
            ray=LineString([(p.x+sg*nrm[0]*0.3,p.y+sg*nrm[1]*0.3),(p.x+sg*nrm[0]*40,p.y+sg*nrm[1]*40)])
            best=None
            for j in tE.query(ray):
                if j==i:continue
                it=ray.intersection(EL[j])
                if it.is_empty:continue
                pts=[g for g in getattr(it,'geoms',[it]) if g.geom_type=='Point']
                for h in pts:
                    sj=EL[j].project(h);a=EL[j].interpolate(max(0,sj-1));b=EL[j].interpolate(min(EL[j].length,sj+1))
                    dj=np.array([b.x-a.x,b.y-a.y]);dj/=np.linalg.norm(dj)+1e-9
                    if abs(dj@d)<0.9:continue
                    dist=Point(p).distance(h)
                    if best is None or dist<best[0]:best=(dist,j,h)
            if best is None or best[0]<3:continue
            seg=LineString([(p.x,p.y),(best[2].x,best[2].y)])
            nm=sum(1 for m in tM.query(seg) if seg.intersects(MK[m]))
            if nm>=2:
                out.append((i,best[1],(p.x+best[2].x)/2,(p.y+best[2].y)/2,best[0],d[0],d[1],s))
pickle.dump((E,out),open('pairs.pkl','wb'))
print(len(out))
