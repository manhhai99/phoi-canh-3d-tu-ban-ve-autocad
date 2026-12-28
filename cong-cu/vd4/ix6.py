import pickle,numpy as np
from scipy.interpolate import UnivariateSpline
A,z,off=pickle.load(open('ix5.pkl','rb'))
a0=np.array([-1415,1723.]);a1=np.array([-1615.4,907.7]);ax=(a0-a1)/np.linalg.norm(a0-a1);nx=np.array([-ax[1],ax[0]])
def dirs(b):
    d=np.gradient(b[:,:2],axis=0);return d/(np.linalg.norm(d,axis=1)[:,None]+1e-9)
pinS=[]
for n,b in enumerate(A):
    if len(b)<2:continue
    v=b[:,:2]-a1;lat=v@nx;par=np.abs(dirs(b)@ax)>np.cos(np.radians(12))
    if np.mean((np.abs(lat)<26)&par)>0.7 and np.median(b[:,2])>25 and z[off[n]:off[n+1]].max()<0.5:pinS.append(n)
P=np.vstack([A[n] for n in pinS]);v=P[:,:2]-a1;t=v@ax;l=v@nx
print(len(pinS),t.min(),t.max())
o=np.argsort(t);tt,ll,ww=t[o],l[o],P[o,2]
tt,iu=np.unique(np.round(tt,1),return_index=True);ll=ll[iu];ww=ww[iu]
sp=UnivariateSpline(tt,ll,s=len(tt)*2.0,k=3)
T=np.arange(tt.min(),tt.max(),3.0)
W=np.interp(T,tt,np.convolve(ww,np.ones(21)/21,'same'));W=np.clip(W,30,40)
xy=a1+np.outer(T,ax)+np.outer(sp(T),nx)
new=[np.c_[xy,W]];print(len(T),np.median(ww))
keep=[n for n in range(len(A)) if n not in pinS]
A2=[A[n] for n in keep]+new
z2=np.concatenate([z[off[n]:off[n+1]] for n in keep]+[np.zeros(len(b)) for b in new])
off2=np.cumsum([0]+[len(b) for b in A2])
pickle.dump((A2,z2,off2),open('ix6.pkl','wb'))
