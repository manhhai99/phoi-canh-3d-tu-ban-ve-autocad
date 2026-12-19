import cv2,numpy as np
A=cv2.imread('/home/user/phoi-canh-kcn-que-vo/sat.jpg',0)   # old, world-referenced
B=cv2.imread('pdf2/small8.jpg',0)
s=cv2.SIFT_create(20000)
ka,da=s.detectAndCompute(A,None); kb,db=s.detectAndCompute(B,None)
m=cv2.BFMatcher().knnMatch(db,da,k=2)
g=[x for x,y in m if x.distance<.75*y.distance]
pb=np.float32([kb[x.queryIdx].pt for x in g]); pa=np.float32([ka[x.trainIdx].pt for x in g])
M,inl=cv2.estimateAffinePartial2D(pb,pa,ransacReprojThreshold=3,maxIters=20000)
print(len(g),inl.sum(),M, 'scale',np.hypot(M[0,0],M[1,0]),'rot',np.degrees(np.arctan2(M[1,0],M[0,0])))
np.save('pdf2/M_small8_to_old.npy',M)
