import cv2,json,numpy as np,os,sys
cv2.setNumThreads(4)
R=json.load(open('/tmp/claude-0/s/133469750996/scratchpad/ge/reg.json'))
PRI={'ANHVT_1e8ce643_NET.jpg':.12}
GAIN=json.load(open('/tmp/claude-0/s/133469750996/scratchpad/ge/gain.json'))
IM={}
def load():
    for n in R:
        if n not in IM: IM[n]=cv2.imread('/tmp/claude-0/s/133469750996/scratchpad/ge/src/TRacPT_H/'+n)
def render(x0,y1,res,w,h,feather=350):
    """world TL (x0,y1), res m/px -> BGR image w x h"""
    load()
    acc=np.zeros((h,w,3),np.float32); ws=np.zeros((h,w),np.float32)
    Mw=np.array([[1/res,0,-x0/res],[0,-1/res,y1/res],[0,0,1]])
    for n,r in R.items():
        H=np.array(r['H2']); P=Mw@H   # img->outpix
        Pi=np.linalg.inv(P)
        # quick bbox reject
        c=cv2.perspectiveTransform(np.float32([[0,0],[r['w'],0],[r['w'],r['h']],[0,r['h']]])[None],P)[0]
        if c[:,0].max()<0 or c[:,0].min()>w or c[:,1].max()<0 or c[:,1].min()>h: continue
        im=IM[n]; s=res/ np.sqrt(abs(np.linalg.det(H[:2,:2])))  # out px per img px ratio
        if s>1.5:  # downsample source first to avoid aliasing
            k=s; small=cv2.resize(im,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA)
            D=np.diag([1/k,1/k,1.0]); Pk=P@np.linalg.inv(D); src=small
        else: Pk=P; src=im; k=1
        wp=cv2.warpPerspective(src,Pk,(w,h),flags=cv2.INTER_CUBIC if s<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        den=Pi[2,0]*xx+Pi[2,1]*yy+Pi[2,2]
        u=(Pi[0,0]*xx+Pi[0,1]*yy+Pi[0,2])/den; v=(Pi[1,0]*xx+Pi[1,1]*yy+Pi[1,2])/den
        d=np.minimum(np.minimum(u,r['w']-1-u),np.minimum(v,r['h']-1-v))
        wt=np.clip(d/feather,0,1)**2*PRI.get(n,1.0)
        wt[d<2]=0
        acc+=wp.astype(np.float32)*np.float32(GAIN.get(n,[1,1,1]))*wt[...,None]; ws+=wt
    out=acc/np.maximum(ws,1e-6)[...,None]
    out[ws<1e-6]=(150,160,150)
    return np.clip(out,0,255).astype(np.uint8),ws
def tiles(X0,Y0,X1,Y1,res,tp,outdir,prefix,q=86):
    os.makedirs(outdir,exist_ok=True); L=[]
    tm=tp*res; nx=int(np.ceil((X1-X0)/tm)); ny=int(np.ceil((Y1-Y0)/tm))
    for j in range(ny):
        for i in range(nx):
            x0=X0+i*tm; y1=Y1-j*tm
            im,_=render(x0,y1,res,tp,tp)
            fn=f'{prefix}_{j}_{i}.jpg'; cv2.imwrite(os.path.join(outdir,fn),im,[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_PROGRESSIVE,1])
            L.append(dict(f='sat/'+fn,c=[[x0,y1],[x0+tm,y1],[x0+tm,y1-tm],[x0,y1-tm]]))
            print(fn,flush=True)
    return L
if __name__=='__main__':
    im,ws=render(-9700,8000,6.0,int(14700/6),int(11600/6))
    cv2.imwrite('/tmp/claude-0/s/133469750996/scratchpad/ge/world6.jpg',im)
