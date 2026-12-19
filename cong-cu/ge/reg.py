import cv2,json,numpy as np,glob,os
cv2.setNumThreads(8)
T=json.load(open('ns/mtiles.json'))
X0,X1,Y0,Y1=-8180,2850,-2020,3680; S=2.0
W=int((X1-X0)/S);H=int((Y1-Y0)/S)
ref=np.zeros((H,W,3),np.uint8)
for t in T:
    im=cv2.imread('/home/user/phoi-canh-vung-kcn/'+t['f']); (a,b),(c,d)=t['c'][0],t['c'][2]
    w=int(round((c-a)/S));h=int(round((b-d)/S)); x=int(round((a-X0)/S)); y=int(round((Y1-b)/S))
    sm=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    ref[y:y+h,x:x+w]=sm[:H-y,:W-x][:h,:w]
cv2.imwrite('ge/ref.jpg',ref)
sift=cv2.SIFT_create(40000)
g=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY); kr,dr=sift.detectAndCompute(g,(g>0).astype(np.uint8)*255)
print('ref kp',len(kr))
fl=cv2.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=80))
out={}
for f in sorted(glob.glob('ge/src/TRacPT_H/*.jpg')):
    im=cv2.imread(f); h0,w0=im.shape[:2]; sc=4096/max(h0,w0)
    sm=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); del im
    gs=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY); k2,d2=sift.detectAndCompute(gs,None)
    m=fl.knnMatch(d2,dr,k=2); good=[a for a,b in m if a.distance<0.75*b.distance]
    p2=np.float32([k2[a.queryIdx].pt for a in good])/sc; pr=np.float32([kr[a.trainIdx].pt for a in good])
    pw=np.c_[X0+pr[:,0]*S, Y1-pr[:,1]*S]
    A,inl=cv2.estimateAffine2D(p2,pw,ransacReprojThreshold=8,maxIters=20000,confidence=.999)
    Hm,inh=cv2.findHomography(p2,pw,cv2.RANSAC,8)
    n=int(inl.sum()); sx=np.hypot(A[0,0],A[1,0]); sy=np.hypot(A[0,1],A[1,1])
    res=np.linalg.norm((p2[inl[:,0]>0]@A[:,:2].T+A[:,2])-pw[inl[:,0]>0],axis=1)
    print(os.path.basename(f),w0,h0,'good',len(good),'inl',n,'H inl',int(inh.sum()),'scale m/px',round(sx,4),round(sy,4),'rot',round(np.degrees(np.arctan2(A[1,0],A[0,0])),3),'rms',round(float(np.sqrt((res**2).mean())),2))
    corners=np.array([[0,0],[w0,0],[w0,h0],[0,h0]],float); cw=corners@A[:,:2].T+A[:,2]
    print('  corners',cw.round())
    out[os.path.basename(f)]=dict(A=A.tolist(),H=Hm.tolist(),w=w0,h=h0,inl=n)
json.dump(out,open('ge/reg.json','w'),indent=1)
