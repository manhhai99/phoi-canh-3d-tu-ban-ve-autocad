import pickle,numpy as np,cv2
from shapely.geometry import LineString
S,links=pickle.load(open('ix1.pkl','rb'))
# fill pieces for links with gaps
F=[]
for n,end,m,i in links:
    p=S[n][end];q=S[m][i];d=np.hypot(*(q[:2]-p[:2]))
    if d<4:continue
    t=np.linspace(0,1,max(2,int(d/3)+1))[:,None]
    def dv(b,k):
        j=min(len(b)-1,k+1);h=max(0,k-1);v=b[j,:2]-b[h,:2];return v/(np.linalg.norm(v)+1e-9)
    d0=dv(S[n],end)*(1 if end else -1);d1=dv(S[m],i)
    if d1@d0<0:d1=-d1
    h00=2*t**3-3*t**2+1;h10=t**3-2*t**2+t;h01=-2*t**3+3*t**2;h11=t**3-t**2
    xy=h00*p[:2]+h10*d*d0+h01*q[:2]+h11*d*d1
    w=(1-t)*p[2]+t*q[2]
    F.append(np.c_[xy,w])
A=S+F
pickle.dump(A,open('ix2.pkl','wb'))
LS=[LineString(a[:,:2]) for a in A]
X=[]
for i in range(len(A)):
    for j in range(i+1,len(A)):
        if not LS[i].intersects(LS[j]):continue
        it=LS[i].intersection(LS[j])
        for g in getattr(it,'geoms',[it]):
            if g.geom_type!='Point':continue
            si=LS[i].project(g);sj=LS[j].project(g)
            def dvec(L,s):
                a=L.interpolate(max(0,s-2));b=L.interpolate(min(L.length,s+2));v=np.array([b.x-a.x,b.y-a.y]);return v/(np.linalg.norm(v)+1e-9)
            ang=np.degrees(np.arccos(min(1,abs(dvec(LS[i],si)@dvec(LS[j],sj)))))
            if ang>12:X.append((i,j,g.x,g.y,ang))
pickle.dump(X,open('ix2x.pkl','wb'))
print(len(A),len(F),len(X))
M=cv2.imread('../nx/mos.png');MX0,MY1=-8600,5700
x0,y0,x1,y1=-2300,900,-900,1900;s=1.3
c=cv2.resize((M[MY1-y1:MY1-y0,x0-MX0:x1-MX0]*0.3).astype(np.uint8),None,fx=s,fy=s)
rng=np.random.default_rng(5)
for n,a in enumerate(A):
    pts=np.c_[(a[:,0]-x0)*s,(y1-a[:,1])*s].astype(np.int32)
    col=tuple(int(k) for k in rng.integers(90,255,3)) if n<len(S) else (255,255,255)
    cv2.polylines(c,[pts],False,col,2 if n<len(S) else 1)
    m=pts[len(pts)//2]
    if n<len(S) and 0<m[0]<c.shape[1] and 0<m[1]<c.shape[0]:cv2.putText(c,str(n),tuple(m+[3,-3]),cv2.FONT_HERSHEY_SIMPLEX,0.45,col,1)
for k,(i,j,x,y,ang) in enumerate(X):
    cv2.circle(c,(int((x-x0)*s),int((y1-y)*s)),5,(0,0,255),2)
cv2.imwrite('ix2.jpg',c)
