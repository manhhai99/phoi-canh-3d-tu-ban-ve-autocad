import cv2,numpy as np,json,sys
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
a=cv2.imread('plan.png');A=a.astype(int);B,G,R=A[...,0],A[...,1],A[...,2]
inA=np.load('inA.npy')>0
inA[:,1470:]=False;inA[800:,:]=False
s,th,tx,ty=np.load('T.npy');c,sn=np.cos(th),np.sin(th)
def w(p):
    p=np.asarray(p,float);return np.c_[s*(c*p[:,0]-sn*p[:,1])+tx,-s*(sn*p[:,0]+c*p[:,1])+ty]
green=(G>140)&(R<140)&(B<120)&(G-R>50)
white=(R>205)&(G>205)&(B>205)
salmon=(R>220)&(G>100)&(G<175)&(B>100)&(B<175)&(R-G>50)
mag=(R>170)&(G<110)&(B>150)
blue=(B>150)&(R<90)&(G<110)
dark=(R<80)&(G<80)&(B<80)
k=lambda r:np.ones((r,r),np.uint8)
pav=(inA&~green&~white&~salmon).astype(np.uint8)
pav=cv2.morphologyEx(pav,cv2.MORPH_OPEN,k(2));pav=cv2.morphologyEx(pav,cv2.MORPH_CLOSE,k(3))
# remove thin lines: keep pixels with local density
den=cv2.blur(pav.astype(np.float32),(5,5));pav=((den>0.55)&(pav>0)).astype(np.uint8)
pav=cv2.morphologyEx(pav,cv2.MORPH_CLOSE,k(5));pav=cv2.morphologyEx(pav,cv2.MORPH_OPEN,k(3))
apr_seed=cv2.dilate((blue|dark).astype(np.uint8),k(15))
def polys(mask,minpx=20,eps=0.8):
    cs,h=cv2.findContours(mask.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    out=[]
    if h is None:return out
    h=h[0]
    for i,cn in enumerate(cs):
        if h[i][3]!=-1:continue
        if cv2.contourArea(cn)<minpx:continue
        ext=cv2.approxPolyDP(cn,eps,True)[:,0]
        holes=[cv2.approxPolyDP(cs[j],eps,True)[:,0] for j in range(len(cs)) if h[j][3]==i and cv2.contourArea(cs[j])>6]
        if len(ext)<3:continue
        p=Polygon(w(ext),[w(hh) for hh in holes if len(hh)>=3]).buffer(0)
        p=p.buffer(8,join_style=1).buffer(-10,join_style=1).buffer(2).simplify(3)
        for q in (p.geoms if hasattr(p,'geoms') else [p]):
            if q.geom_type=='Polygon' and q.area>200:out.append(q)
    return out
apron=pav&apr_seed;twy=pav&~apr_seed
P_twy=polys(twy,40);P_apr=polys(apron,40)
# buildings
def boxes(mask,H,minpx=8):
    out=[];n,lab,st,cen=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
    ang=np.radians(19)
    for i in range(1,n):
        if st[i,4]<minpx:continue
        ys,xs=np.where(lab==i)
        # rotate to runway axis frame (image)
        u=xs*np.cos(ang)-ys*np.sin(ang);v=xs*np.sin(ang)+ys*np.cos(ang)
        # bands of 4 px in v
        for v0 in np.arange(np.floor(v.min()),v.max()+1,4):
            m=(v>=v0)&(v<v0+4)
            if m.sum()<4:continue
            uu=np.sort(u[m]);
            # split runs
            br=np.where(np.diff(uu)>2.5)[0];segs=np.split(uu,br+1)
            for sg in segs:
                if len(sg)<3 or sg[-1]-sg[0]<2:continue
                cu=(sg[0]+sg[-1])/2;cv=v0+2
                x=cu*np.cos(ang)+cv*np.sin(ang);y=-cu*np.sin(ang)+cv*np.cos(ang)
                X=w([[x,y]])[0];L=(sg[-1]-sg[0]+1)*s;W=4*s
                out.append([round(X[0],1),round(X[1],1),round(19+np.degrees(th),2),round(L,1),round(W,1),H,0])
    return out
sal=cv2.morphologyEx((salmon&inA).astype(np.uint8),cv2.MORPH_OPEN,k(3))
mg=cv2.morphologyEx((mag&inA).astype(np.uint8),cv2.MORPH_OPEN,k(3))
dk=cv2.morphologyEx((dark&inA).astype(np.uint8),cv2.MORPH_CLOSE,k(3))
FAC=boxes(sal,26,10)+boxes(mg,14,10)
P_park=polys(cv2.morphologyEx(dk,cv2.MORPH_CLOSE,k(5)),30)
# planes
n,lab,st,cen=cv2.connectedComponentsWithStats((blue&inA).astype(np.uint8),8)
bmask=(sal|mg).astype(np.uint8)
dt,lbl=cv2.distanceTransformWithLabels(1-bmask,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
ys,xs=np.where(bmask>0)
PL=[]
for i in range(1,n):
    if st[i,4]<6 or st[i,4]>200:continue
    x,y=cen[i];X=w([[x,y]])[0]
    # direction to nearest building pixel
    d=np.hypot(xs-x,ys-y);j=np.argmin(d)
    if d[j]<25:
        vx,vy=xs[j]-x,ys[j]-y;ang=np.degrees(np.arctan2(-vy,vx))  # world angle (y up)
        base=19+np.degrees(th);cand=[base+90,base-90,base,base+180]
        ang=min(cand,key=lambda q:abs((ang-q+180)%360-180))
    else:ang=19+np.degrees(th)
    PL.append([round(X[0],1),round(X[1],1),round(float(ang),1),1.0 if st[i,4]>25 else 0.85])
# runways (thresholds picked on plan)
RW=[((200,425),(707,250)),((317,452),(870,257)),((550,682),(1120,472))]
RWY=[]
for p,q in RW:
    P2=w([p,q]);cc=P2.mean(0);v=P2[1]-P2[0]
    RWY.append([round(cc[0],1),round(cc[1],1),round(float(np.degrees(np.arctan2(v[1],v[0]))),3),round(float(np.hypot(*v)),0),60])
tw=w([[517,650]])[0]
rg=lambda p:[[float(v) for v in np.round(np.array(p.exterior.coords[:-1]).ravel(),1)]]+[[float(v) for v in np.round(np.array(h.coords[:-1]).ravel(),1)] for h in p.interiors]
json.dump({'twy':[rg(p) for p in P_twy],'apron':[rg(p) for p in P_apr],
 'fac':FAC,'park':[rg(p) for p in P_park],'planes':PL,'rwy':RWY,'tower':[round(tw[0],1),round(tw[1],1)]},open('apt_new.json','w'))
print(len(P_twy),len(P_apr),len(FAC),len(PL),RWY)
viz=np.full(a.shape,255,np.uint8);viz[twy>0]=(120,120,120);viz[apron>0]=(180,180,170);viz[sal>0]=(120,120,250);viz[mg>0]=(230,0,230);viz[dk>0]=(0,0,0)
for p,q in RW:cv2.line(viz,p,q,(0,0,255),2)
cv2.imwrite('viz.png',viz)
