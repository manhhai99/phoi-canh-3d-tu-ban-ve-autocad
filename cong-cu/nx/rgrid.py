import pickle,cv2,numpy as np,sys
M=cv2.imread('mos.png');MX0,MY1=-8600,5700
A=pickle.load(open(sys.argv[1],'rb'))
def crop(cx,cy,th,u0,u1,v0,v1,fn,s=0.8,step=50):
    t=np.radians(th);W,H=int((u1-u0)*s),int((v1-v0)*s)
    pu,pv=np.meshgrid(np.arange(W),np.arange(H));u=u0+pu/s;v=v1-pv/s
    X=cx+u*np.cos(t)-v*np.sin(t);Y=cy+u*np.sin(t)+v*np.cos(t)
    c=cv2.remap(M,(X-MX0).astype(np.float32),(MY1-Y).astype(np.float32),cv2.INTER_AREA if False else cv2.INTER_LINEAR)
    def tp(x,y):
        dx,dy=x-cx,y-cy;uu=dx*np.cos(t)+dy*np.sin(t);vv=-dx*np.sin(t)+dy*np.cos(t);return [int((uu-u0)*s),int((v1-vv)*s)]
    for a in A:
        gs=a['geom'].geoms if hasattr(a['geom'],'geoms') else [a['geom']]
        for p in gs:cv2.polylines(c,[np.array([tp(x,y) for x,y in p.exterior.coords],np.int32)],True,{'man':(255,0,255)}.get(a['src'],(0,255,255)),2)
    for U in range(int(np.ceil(u0/step)*step),int(u1),step):
        q=int((U-u0)*s);cv2.line(c,(q,0),(q,H),(255,255,255) if U%100==0 else (150,150,150),1)
        if U%100==0:cv2.putText(c,str(U),(q+2,14),cv2.FONT_HERSHEY_SIMPLEX,0.42,(255,255,255),1)
    for V in range(int(np.ceil(v0/step)*step),int(v1),step):
        q=int((v1-V)*s);cv2.line(c,(0,q),(W,q),(255,255,255) if V%100==0 else (150,150,150),1)
        if V%100==0:cv2.putText(c,str(V),(2,q-3),cv2.FONT_HERSHEY_SIMPLEX,0.42,(255,255,255),1)
    cv2.imwrite(fn,c)
for a in sys.argv[2:]:
    n,*v=a.split(',');v=list(map(float,v));crop(*v[:7],n+'.jpg',s=v[7] if len(v)>7 else 0.8)
