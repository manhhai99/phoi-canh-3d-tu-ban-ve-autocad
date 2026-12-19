import cv2,numpy as np,json,os
cv2.setNumThreads(4)
M=np.load('pdf2/M_small8_to_old.npy')
# old px (u=col,v=row) -> world: y=-834.2+u*2782.4/2509 ; x=-2659.9+v*4541.6/4096
def full2world(X,Y):
    u=M[0,0]*X/8+M[0,1]*Y/8+M[0,2]; v=M[1,0]*X/8+M[1,1]*Y/8+M[1,2]
    return (-2659.9+v*4541.6/4096, -834.2+u*2782.4/2509)
A=cv2.imread('pdf2/full.jpg'); H,W=A.shape[:2]
f=2; A=cv2.resize(A,(W//f,H//f),interpolation=cv2.INTER_AREA); h,w=A.shape[:2]
print('ds',w,h, 'm/px', np.hypot(*np.subtract(full2world(f,0),full2world(0,0))))
# fade border to far-plane colour
fc=np.array([0x50,0x66,0x59],np.float32)  # BGR of #596650
m=int(0.05*min(w,h))
yy=np.minimum(np.arange(h),np.arange(h)[::-1]); xx=np.minimum(np.arange(w),np.arange(w)[::-1])
fy=np.clip(yy/m,0,1); fx=np.clip(xx/m,0,1)
os.makedirs('/home/user/phoi-canh-kcn-que-vo/sat',exist_ok=True)
T=3000; tiles=[]
for ty in range(0,h,T):
    for tx in range(0,w,T):
        t=A[ty:ty+T,tx:tx+T].astype(np.float32); th,tw=t.shape[:2]
        k=(fy[ty:ty+th,None]*fx[None,tx:tx+tw])[...,None]; k=k*k*(3-2*k)
        t=(t*k+fc*(1-k)).astype(np.uint8)
        name=f'sat/t_{ty//T}_{tx//T}.jpg'
        cv2.imwrite('/home/user/phoi-canh-kcn-que-vo/'+name,t,[cv2.IMWRITE_JPEG_QUALITY,80])
        # corners in uv order: (u0,v1),(u1,v1),(u1,v0),(u0,v0) => image TL,TR,BR,BL
        X0,Y0,X1,Y1=tx*f,ty*f,(tx+tw)*f,(ty+th)*f
        c=[full2world(X0,Y0),full2world(X1,Y0),full2world(X1,Y1),full2world(X0,Y1)]
        tiles.append(dict(f=name,c=[[round(a,1),round(b,1)] for a,b in c]))
json.dump(tiles,open('pdf2/tiles.json','w'))
print(len(tiles)); 
corn=[full2world(0,0),full2world(W,0),full2world(W,H),full2world(0,H)]; print([[round(a),round(b)] for a,b in corn])
