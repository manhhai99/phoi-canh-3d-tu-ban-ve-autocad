import json,numpy as np,pickle,cv2,heapq
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter1d
D=json.load(open('/home/user/phoi-canh-3d-tu-ban-ve-autocad/du-an/phoi-canh-vung-kcn/model.json'))
R=np.array([r[:12] for r in D['ramps']]).reshape(-1,4,3)
R[:,:,0]-=41;R[:,:,1]-=13.5
C=R.mean(1);dv=R[:,1,:2]-R[:,0,:2];dv/=np.linalg.norm(dv,axis=1)[:,None]+1e-9
T=cKDTree(C[:,:2])
A=pickle.load(open('ix2.pkl','rb'));X=pickle.load(open('ix2x.pkl','rb'))
G=0.05
def dirs(b):
    d=np.gradient(b[:,:2],axis=0) if len(b)>1 else np.array([[1.,0]]);return d/(np.linalg.norm(d,axis=1)[:,None]+1e-9)
Z=[]
for b in A:
    d=dirs(b);z=np.full(len(b),np.nan)
    for i,p in enumerate(b[:,:2]):
        ids=[k for k in T.query_ball_point(p,14) if abs(dv[k]@d[i])>0.85]
        if ids:z[i]=np.median(C[ids,2])
    ok=~np.isnan(z);s=np.arange(len(b))
    if ok.any():
        zi=np.interp(s,s[ok],z[ok]);
        # distance (in samples) to nearest data
        dd=np.min(np.abs(s[:,None]-s[ok][None,:]),axis=1);zi[dd>15]=np.nan
        z=zi
    Z.append(z)
off=np.cumsum([0]+[len(b) for b in A]);N=off[-1]
XY=np.vstack([b[:,:2] for b in A]);seg=np.concatenate([np.full(len(b),n) for n,b in enumerate(A)]);DD=np.vstack([dirs(b) for b in A])
z=np.concatenate(Z)
TT=cKDTree(XY);pairs=np.array([(u,v) for u,v in TT.query_pairs(4.5) if seg[u]!=seg[v] and abs(DD[u]@DD[v])>0.94])
adj=[[] for _ in range(N)]
for n in range(len(A)):
    for i in range(off[n],off[n+1]-1):
        w=np.hypot(*(XY[i]-XY[i+1]));adj[i].append((i+1,w));adj[i+1].append((i,w))
for u,v in pairs:
    w=max(0.5,np.hypot(*(XY[u]-XY[v])));adj[u].append((v,w));adj[v].append((u,w))
# fill NaN by graph nearest-known diffusion: unknown -> 0 baseline then envelope later
known=~np.isnan(z);z[~known]=0
def smooth(z,it=20):
    for _ in range(it):
        for n in range(len(A)):
            a,b=off[n],off[n+1]
            if b-a>3:z[a:b]=uniform_filter1d(z[a:b],5,mode='nearest')
        if len(pairs):m=(z[pairs[:,0]]+z[pairs[:,1]])/2;z[pairs[:,0]]=m;z[pairs[:,1]]=m
    return z
def env_up(src,val):
    e=np.full(N,-1e9);h=[]
    for s,v in zip(src,val):
        if v>e[s]:e[s]=v;h.append((-v,s))
    heapq.heapify(h)
    while h:
        nv,u=heapq.heappop(h);nv=-nv
        if nv<e[u]:continue
        for v,w in adj[u]:
            c=nv-G*w
            if c>e[v]+1e-6:e[v]=c;heapq.heappush(h,(-c,v))
    return e
def dist_from(src):
    d=np.full(N,1e9);h=[(0.0,s) for s in src]
    for s in src:d[s]=0
    heapq.heapify(h)
    while h:
        dd,u=heapq.heappop(h)
        if dd>d[u]:continue
        for v,w in adj[u]:
            if dd+w<d[v]:d[v]=dd+w;heapq.heappush(h,(dd+w,v))
    return d
# free ends: endpoints with degree<=1 (only internal neighbor)
deg=np.array([len(a) for a in adj])
free=[off[n] for n in range(len(A)) if deg[off[n]]<=1]+[off[n+1]-1 for n in range(len(A)) if deg[off[n+1]-1]<=1]
a0=np.array([-1415,1723.]);a1=np.array([-1615.4,907.7]);ax=(a0-a1)/np.linalg.norm(a0-a1)
v=XY-a1;lat=np.abs(v[:,0]*ax[1]-v[:,1]*ax[0]);par=np.abs(DD@ax)>np.cos(np.radians(12))
pinS=set(n for n in range(len(A)) if np.mean((lat[off[n]:off[n+1]]<26)&par[off[n]:off[n+1]])>0.7 and np.median(A[n][:,2])>5)
pin=np.isin(seg,list(pinS));print('pinned segs',sorted(pinS))
z[pin]=0
z=smooth(z);z[pin]=0
def kk(i,x,y):return off[i]+int(np.argmin(np.hypot(A[i][:,0]-x,A[i][:,1]-y)))
CR=[]
for i,j,x,y,ang in X:
    if ang<20:continue
    ki,kj=kk(i,x,y),kk(j,x,y);d=dist_from([ki])[kj]
    if d<200:print('skip',i,j,round(d));continue
    CR.append((i,j,x,y))
for rnd in range(6):
    src=[];val=[]
    for i,j,x,y in CR:
        ki,kj=kk(i,x,y),kk(j,x,y)
        if abs(z[ki]-z[kj])<7.5:
            up,lo,ku,kl=(i,j,ki,kj) if z[ki]>=z[kj] else (j,i,kj,ki)
            if up in pinS:up,lo,ku,kl=lo,up,kl,ku
            if up in pinS:continue
            tgt=z[kl]+8.0
            ids=np.arange(off[up],off[up+1]);dd=np.hypot(XY[ids,0]-x,XY[ids,1]-y)
            for u in ids[dd<A[lo][kl-off[lo],2]/2+10]:src.append(u);val.append(tgt)
    if src:z=np.minimum(np.maximum(z,env_up(src,val)),18.5)
    # downward limit from ground nodes & free ends
    g0=list(np.where(z<0.3)[0])+free
    lim=G*dist_from(g0);z=np.minimum(z,lim)
    z=smooth(z,5);z[pin]=0
z=np.minimum(z,18.5);z[z<0.6]=0
print('free',len(free))
for i,j,x,y in CR:
    ki,kj=kk(i,x,y),kk(j,x,y)
    if abs(z[ki]-z[kj])<6:print('viol',i,j,round(x),round(y),round(z[ki],1),round(z[kj],1))
pickle.dump((A,z,off),open('ix5.pkl','wb'))
M=cv2.imread('../nx/mos.png');MX0,MY1=-8600,5700
x0,y0,x1,y1=-2300,900,-900,1900;s=1.3
c=cv2.resize((M[MY1-y1:MY1-y0,x0-MX0:x1-MX0]*0.3).astype(np.uint8),None,fx=s,fy=s)
cm=cv2.applyColorMap(np.arange(256,dtype=np.uint8).reshape(-1,1),cv2.COLORMAP_JET)[:,0]
for n,b in enumerate(A):
    for i in range(len(b)-1):
        k=off[n]+i;col=tuple(int(v) for v in cm[int(min(255,z[k]/17*255))])
        cv2.line(c,(int((b[i,0]-x0)*s),int((y1-b[i,1])*s)),(int((b[i+1,0]-x0)*s),int((y1-b[i+1,1])*s)),col,3)
    m=b[len(b)//2];cv2.putText(c,'%d'%n,(int((m[0]-x0)*s)+3,int((y1-m[1])*s)-3),cv2.FONT_HERSHEY_SIMPLEX,0.4,(255,255,255),1)
cv2.imwrite('ix5.jpg',c)
