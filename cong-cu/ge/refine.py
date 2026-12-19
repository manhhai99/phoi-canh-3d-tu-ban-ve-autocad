import cv2,json,numpy as np,os
cv2.setNumThreads(4)
R=json.load(open('ge/reg.json')); T=json.load(open('ns/mtiles.json'))
X0,X1,Y0,Y1=-8180,2850,-2020,3680; S=1.0
W=int((X1-X0)/S);H=int((Y1-Y0)/S)
ref=np.zeros((H,W),np.uint8)
for t in T:
    im=cv2.imread('/home/user/phoi-canh-vung-kcn/'+t['f'],0); (a,b),(c,d)=t['c'][0],t['c'][2]
    w=int(round((c-a)/S));h=int(round((b-d)/S)); x=int(round((a-X0)/S)); y=int(round((Y1-b)/S))
    sm=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); ref[y:y+h,x:x+w]=sm[:H-y,:W-x][:h,:w]
# world->refpix
Mw=np.array([[1/S,0,-X0/S],[0,-1/S,Y1/S],[0,0,1]])
sift=cv2.SIFT_create()
for name,r in R.items():
    Hm=np.array(r['H']); im=cv2.imread('ge/src/TRacPT_H/'+name,0)
    P=Mw@Hm
    wp=cv2.warpPerspective(im,P,(W,H),flags=cv2.INTER_AREA); del im
    mask=(wp>0)&(ref>0)
    src=[];dst=[]
    # local block matching on grid via SIFT per 1024 block
    B=1024
    for by in range(0,H-B//2,B//2):
        for bx in range(0,W-B//2,B//2):
            m=mask[by:by+B,bx:bx+B]
            if m.mean()<.5: continue
            a=wp[by:by+B,bx:bx+B]; b=ref[by:by+B,bx:bx+B]
            ka,da=sift.detectAndCompute(a,None); kb,db=sift.detectAndCompute(b,None)
            if da is None or db is None or len(ka)<20 or len(kb)<20: continue
            mm=cv2.BFMatcher().knnMatch(da,db,k=2); g=[x for x,y in mm if x.distance<.7*y.distance]
            if len(g)<12: continue
            pa=np.float32([ka[x.queryIdx].pt for x in g]); pb=np.float32([kb[x.trainIdx].pt for x in g])
            d=pb-pa; med=np.median(d,0); ok=np.linalg.norm(d-med,axis=1)<3
            if ok.sum()<8: continue
            src+=list(pa[ok]+[bx,by]); dst+=list(pb[ok]+[bx,by])
    src=np.float32(src);dst=np.float32(dst)
    C,inl=cv2.findHomography(src,dst,cv2.RANSAC,3)
    res=np.linalg.norm(cv2.perspectiveTransform(src[None],C)[0]-dst,axis=1)[inl[:,0]>0]
    print(name,'pts',len(src),'inl',int(inl.sum()),'rms',round(float(np.sqrt((res**2).mean())),2),'shift',np.round(np.median(dst-src,0),2))
    Hn=np.linalg.inv(Mw)@C@P   # img->world
    r['H2']=Hn.tolist(); r['n2']=int(inl.sum())
json.dump(R,open('ge/reg.json','w'),indent=1)
