import pickle,numpy as np,cv2
from shapely.geometry import LineString,Point
segs=pickle.load(open('segs.pkl','rb'))
def resample(a,st=3.0):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))]
    if d[-1]<st:return None
    s=np.linspace(0,d[-1],max(2,int(d[-1]/st)+1))
    return np.c_[np.interp(s,d,a[:,0]),np.interp(s,d,a[:,1]),np.interp(s,d,a[:,2])]
S=[]
for a in segs:
    if len(a)<2:continue
    b=resample(a)
    if b is None or np.median(b[:,2])>45:continue
    # smooth xy lightly
    if len(b)>5:
        k=np.ones(3)/3;b[1:-1,0]=np.convolve(b[:,0],k,'valid');b[1:-1,1]=np.convolve(b[:,1],k,'valid')
    S.append(b)
def dirv(b,i):
    j=min(len(b)-1,i+1);h=max(0,i-1);v=b[j,:2]-b[h,:2];return v/(np.linalg.norm(v)+1e-9)
allp=np.vstack([np.c_[b[:,:2],np.full(len(b),n),np.arange(len(b))] for n,b in enumerate(S)])
links=[]
for n,b in enumerate(S):
    for end in (0,len(b)-1):
        p=b[end,:2];d=dirv(b,end)*(1 if end else -1)
        v=allp[:,:2]-p;dist=np.hypot(v[:,0],v[:,1])
        ok=(allp[:,2]!=n)&(dist<70)&(dist>0.5)
        best=None
        for idx in np.where(ok)[0]:
            m=int(allp[idx,2]);i=int(allp[idx,3])
            u=v[idx]/dist[idx]
            if dist[idx]>4 and u@d<np.cos(np.radians(25)):continue
            dm=dirv(S[m],i)
            if abs(dm@d)<np.cos(np.radians(30)):continue
            lat=abs(d[0]*v[idx][1]-d[1]*v[idx][0])
            if lat>max(4,(b[end,2]+S[m][i,2])/2*0.6) and dist[idx]>4:continue
            sc=dist[idx]+3*lat
            if best is None or sc<best[0]:best=(sc,m,i)
        if best:links.append((n,end,best[1],best[2]))
pickle.dump((S,links),open('ix1.pkl','wb'))
print(len(S),len(links))
