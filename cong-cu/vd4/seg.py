import pickle,numpy as np,cv2,collections
from scipy.ndimage import median_filter
E,out=pickle.load(open('pairs.pkl','rb'))
grp=collections.defaultdict(list)
for o in out:
    i,j=o[0],o[1];grp[(min(i,j),max(i,j),i)].append(o)
# choose per unordered pair the origin with more samples
best={}
for (a,b,i),L in grp.items():
    if (a,b) not in best or len(L)>len(best[(a,b)]):best[(a,b)]=L
S=[]
for k,L in best.items():
    L=sorted(L,key=lambda o:o[7]);cur=[L[0]]
    for o in L[1:]:
        if o[7]-cur[-1][7]>9:S.append(cur);cur=[o]
        else:cur.append(o)
    S.append(cur)
S=[s for s in S if len(s)>=3]
segs=[]
for s in S:
    a=np.array([[o[2],o[3],o[4]] for o in s])
    if len(a)>=5:a[:,2]=median_filter(a[:,2],5,mode='nearest')
    segs.append(a)
pickle.dump(segs,open('segs.pkl','wb'))
M=cv2.imread('../nx/mos.png');MX0,MY1=-8600,5700
x0,y0,x1,y1=-2400,700,-850,2050;s=1.0
c=(M[MY1-y1:MY1-y0,x0-MX0:x1-MX0]*0.35).astype(np.uint8)
rng=np.random.default_rng(3)
for n,a in enumerate(segs):
    pts=np.c_[(a[:,0]-x0)*s,(y1-a[:,1])*s].astype(np.int32)
    col=tuple(int(k) for k in rng.integers(90,255,3))
    cv2.polylines(c,[pts],False,col,2)
    m=pts[len(pts)//2]
    if 0<m[0]<c.shape[1] and 0<m[1]<c.shape[0]:cv2.putText(c,str(n),tuple(m+[3,-3]),cv2.FONT_HERSHEY_SIMPLEX,0.42,col,1)
cv2.imwrite('segs.jpg',c);print(len(segs),sum(len(a) for a in segs))
