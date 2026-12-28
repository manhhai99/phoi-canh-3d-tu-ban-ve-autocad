import pickle,json,cv2,numpy as np
from skimage.segmentation import felzenszwalb
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from shapely import affinity
md='/home/user/phoi-canh-3d-tu-ban-ve-autocad/du-an/phoi-canh-vung-kcn/'
D=json.load(open(md+'model.json'));M=cv2.imread('mos.png');MX0,MY1=-8600,5700
FP=pickle.load(open('fp.pkl','rb'))
def poly(r):return Polygon(np.array(r).reshape(-1,2)).buffer(0)
res=[]
for g in (4,6,7):
    yard=unary_union([poly(L['r'][0]) for L in D['layers'] if L['g']==g and L['k'] in('yard',)]).buffer(8)
    RG=unary_union([poly(R['r']) for R in D['ranh'] if R['g']==g])
    have=unary_union([o['geom'] for o in FP if o['g']==g and o['src']=='OpenStreetMap']).buffer(3)
    x0,y0,x1,y1=[int(v) for v in RG.bounds];S=2.0
    c0=M[MY1-y1:MY1-y0,x0-MX0:x1-MX0];c=cv2.resize(c0,None,fx=1/S,fy=1/S,interpolation=cv2.INTER_AREA)
    gray=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32);gm=cv2.magnitude(cv2.Sobel(gray,cv2.CV_32F,1,0),cv2.Sobel(gray,cv2.CV_32F,0,1))
    hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);lab=cv2.cvtColor(cv2.bilateralFilter(c,9,40,5),cv2.COLOR_BGR2LAB)
    veg=((hsv[...,0]>22)&(hsv[...,0]<95)&(hsv[...,1]>45)).astype(np.uint8)
    cand=[]
    for sc in (250,500,1000):
        seg=felzenszwalb(lab,scale=sc,sigma=0.6,min_size=150)
        for k in range(seg.max()+1):
            m=(seg==k).astype(np.uint8);a=m.sum()*S*S
            if a<800 or a>70000:continue
            cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cc=max(cs,key=cv2.contourArea)
            (cx,cy),(w,h),ang=cv2.minAreaRect(cc);ra=w*h*S*S
            if a/ra<0.82:continue
            sw,lw=sorted((w*S,h*S))
            if sw<18 or lw/sw>6:continue
            if veg[m>0].mean()>0.12:continue
            # edge contrast on boundary ring vs interior
            er=cv2.erode(m,np.ones((5,5),np.uint8));ring=cv2.dilate(m,np.ones((3,3),np.uint8))-er
            ec=gm[ring>0].mean()/(gm[er>0].mean()+1)
            if ec<2.2:continue
            X=x0+cx*S;Y=y1-cy*S
            rp=affinity.rotate(box(X-w*S/2,Y-h*S/2,X+w*S/2,Y+h*S/2),-ang,origin=(X,Y))
            if not yard.contains(rp.centroid) or not RG.buffer(10).contains(rp):continue
            if rp.intersection(have).area>0.15*rp.area:continue
            cand.append(dict(g=g,geom=rp,src='det',ec=float(ec),fill=a/ra,sc=sc))
    # NMS: keep higher ec, drop overlaps
    cand.sort(key=lambda d:-d['ec']);keep=[]
    for d in cand:
        if all(d['geom'].intersection(k['geom']).area<0.3*min(d['geom'].area,k['geom'].area) for k in keep):keep.append(d)
    print(g,len(cand),len(keep));res+=keep
for i,d in enumerate(res):d['id']=i
pickle.dump(res,open('det2.pkl','wb'))
# overlay with ids
col={'OpenStreetMap':(0,255,255),'Google Open Buildings':(255,0,255),'Microsoft ML Buildings':(0,128,255)}
for g in (4,6,7):
    RG=unary_union([poly(R['r']) for R in D['ranh'] if R['g']==g]);x0,y0,x1,y1=[int(v) for v in RG.bounds]
    c=M[MY1-y1:MY1-y0,x0-MX0:x1-MX0].copy()
    for o in FP:
        if o['g']!=g:continue
        gs=o['geom'].geoms if hasattr(o['geom'],'geoms') else [o['geom']]
        for p in gs:cv2.polylines(c,[np.array([[x-x0,y1-y] for x,y in p.exterior.coords],np.int32)],True,col[o['src']],2)
    for d in res:
        if d['g']!=g:continue
        p=d['geom'];cv2.polylines(c,[np.array([[x-x0,y1-y] for x,y in p.exterior.coords],np.int32)],True,(0,0,255),3)
        q=p.centroid;cv2.putText(c,str(d['id']),(int(q.x-x0)-15,int(y1-q.y)+8),cv2.FONT_HERSHEY_SIMPLEX,1.0,(0,0,255),3)
    cv2.imwrite(f'd2_{g}.jpg',c)
