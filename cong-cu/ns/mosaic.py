import cv2,numpy as np,json
cv2.setNumThreads(4)
QV=json.load(open('pdf2/tiles.json')); NS=json.load(open('ns/tiles.json'))
QD='/home/user/phoi-canh-kcn-que-vo/'; ND='/home/user/phoi-canh-kcn-nam-son-hap-linh/'
X0,X1,Y0,Y1,r=-8180.0,2850.0,-2020.0,3680.0,0.6
TW=3000; NX=int(np.ceil((X1-X0)/r/TW)); NY=int(np.ceil((Y1-Y0)/r/TW))
olive=np.float32([80,102,89])
def bbox(c): xs=[p[0] for p in c]; ys=[p[1] for p in c]; return min(xs),min(ys),max(xs),max(ys)
cache={}
def load(path):
    if path not in cache:
        if len(cache)>8: cache.clear()
        cache[path]=cv2.imread(path)
    return cache[path]
def warp_set(T,D,tx0,ty1,w,h):
    img=np.zeros((h,w,3),np.float32); m=np.zeros((h,w),np.float32)
    for t in T:
        bx=bbox(t['c'])
        if bx[2]<tx0 or bx[0]>tx0+w*r or bx[3]<ty1-h*r or bx[1]>ty1: continue
        im=load(D+t['f']); hh,ww=im.shape[:2]
        src=np.float32([[0,0],[ww,0],[ww,hh],[0,hh]])
        dst=np.float32([[(x-tx0)/r,(ty1-y)/r] for x,y in t['c']])
        M=cv2.getPerspectiveTransform(src,dst)
        wi=cv2.warpPerspective(im,M,(w,h),flags=cv2.INTER_LINEAR).astype(np.float32)
        wm=cv2.warpPerspective(np.ones((hh,ww),np.float32),M,(w,h),flags=cv2.INTER_NEAREST)
        sel=wm>m; img[sel]=wi[sel]; m=np.maximum(m,wm)
    return img,m
def soft(m,er,bl):
    # erode validity by er metres then blur
    m=cv2.morphologyEx((m>0.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    k=int(er/r)*2+1; m=cv2.erode(m,np.ones((k,k),np.uint8),borderType=cv2.BORDER_REPLICATE).astype(np.float32)
    b=int(bl/r)*2+1; return cv2.GaussianBlur(m,(b,b),0)
PAD=300  # px padding so erosion/blur is seamless across output tiles
out=[]
for j in range(NY):
    for i in range(NX):
        w=min(TW,int(round((X1-X0)/r))-i*TW); h=min(TW,int(round((Y1-Y0)/r))-j*TW)
        tx0=X0+i*TW*r; ty1=Y1-j*TW*r
        W,H=w+2*PAD,h+2*PAD; px0=tx0-PAD*r; py1=ty1+PAD*r
        qi,qm=warp_set(QV,QD,px0,py1,W,H); ni,nm=warp_set(NS,ND,px0,py1,W,H)
        qs=soft(qm,110,50); ns_=soft(nm,110,50)
        xs=px0+(np.arange(W)+.5)*r
        seam=np.clip((xs-(-2150))/450,0,1)[None,:]
        wq=qs*np.maximum(seam,1-ns_); wn=ns_*(1-wq)
        tot=wq+wn
        img=(qi*wq[...,None]+ni*wn[...,None]+olive*np.clip(1-tot,0,1)[...,None])
        img=img[PAD:PAD+h,PAD:PAD+w]
        f=f'sat/m_{j}_{i}.jpg'; cv2.imwrite('/home/user/phoi-canh-vung-kcn/'+f,np.clip(img,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,85])
        c=[[tx0,ty1],[tx0+w*r,ty1],[tx0+w*r,ty1-h*r],[tx0,ty1-h*r]]
        out.append(dict(f=f,c=[[round(a,1),round(b,1)] for a,b in c]))
        print(f,flush=True)
json.dump(out,open('ns/mtiles.json','w'))
