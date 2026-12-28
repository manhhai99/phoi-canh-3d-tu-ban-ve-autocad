import pickle,cv2,numpy as np,sys
M=cv2.imread('mos.png');MX0,MY1=-8600,5700
A=pickle.load(open(sys.argv[1],'rb'))
def crop(x0,y0,x1,y1,fn,s=0.8,step=50):
    c=M[int(MY1-y1):int(MY1-y0),int(x0-MX0):int(x1-MX0)].copy()
    for a in A:
        gs=a['geom'].geoms if hasattr(a['geom'],'geoms') else [a['geom']]
        for p in gs:cv2.polylines(c,[np.array([[x-x0,y1-y] for x,y in p.exterior.coords],np.int32)],True,{'seed':(0,0,255),'man':(255,0,255)}.get(a['src'],(0,255,255)),2)
    c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    for X in range(int(np.ceil(x0/step)*step),int(x1),step):
        u=int((X-x0)*s);cv2.line(c,(u,0),(u,c.shape[0]),(255,255,255) if X%100==0 else (160,160,160),1)
        if X%100==0:cv2.putText(c,str(X),(u+2,14),cv2.FONT_HERSHEY_SIMPLEX,0.42,(255,255,255),1)
    for Y in range(int(np.ceil(y0/step)*step),int(y1),step):
        v=int((y1-Y)*s);cv2.line(c,(0,v),(c.shape[1],v),(255,255,255) if Y%100==0 else (160,160,160),1)
        if Y%100==0:cv2.putText(c,str(Y),(2,v-3),cv2.FONT_HERSHEY_SIMPLEX,0.42,(255,255,255),1)
    cv2.imwrite(fn,c)
for a in sys.argv[2:]:
    n,x0,y0,x1,y1=a.split(',');crop(float(x0),float(y0),float(x1),float(y1),n+'.jpg')
