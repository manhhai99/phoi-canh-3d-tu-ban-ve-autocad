import pickle,numpy as np,math
from PIL import Image,ImageDraw,ImageFilter
d=pickle.load(open('pdf/draw.pkl','rb'))
segs=pickle.load(open('in/segs.pkl','rb'))
bx0,bx1,by0,by1=410159-200,412209+200,2336222-200,2337599+200
segs=[p for p in segs if all(bx0<x<bx1 and by0<y<by1 for x,y in p)]
cx,cy=(bx0+bx1)/2,(by0+by1)/2
# initial: x_draw = (y-cy)/s + 3*(700-490), y_draw = (x-cx)/s + 3*(1133-474)
X0,Y0=3*(700-490),3*(1133-474)
R=1.0
# crop PDF region around expected location
px0,py0=X0-1000,Y0-1300; PW,PH=2000,2600
A=Image.new('L',(int(PW/R),int(PH/R))); dr=ImageDraw.Draw(A)
for o in d:
    if len(o[4])>=2: dr.line([((x-px0)/R,(y-py0)/R) for x,y in o[4]],fill=255)
A=np.asarray(A.filter(ImageFilter.GaussianBlur(1.5)),dtype=np.float32); A-=A.mean()
FA=None; res=[]
for s in np.arange(1.33,1.40,0.005):
  for ang in np.arange(-1.5,1.51,0.25):
    a=math.radians(ang); ca,sa=math.cos(a),math.sin(a)
    B=Image.new('L',A.shape[::-1]); db=ImageDraw.Draw(B)
    for p in segs:
        q=[]
        for x,y in p:
            u=(y-cy)/s; v=(x-cx)/s
            u,v=ca*u-sa*v, sa*u+ca*v
            q.append(((u+X0-px0)/R,(v+Y0-py0)/R))
        db.line(q,fill=255)
    B=np.asarray(B.filter(ImageFilter.GaussianBlur(1.5)),dtype=np.float32)
    cc=np.fft.irfft2(np.fft.rfft2(A)*np.conj(np.fft.rfft2(B)),s=A.shape)
    i=np.unravel_index(np.argmax(cc),cc.shape)
    sh=[(i[k] if i[k]<A.shape[k]//2 else i[k]-A.shape[k]) for k in (0,1)]
    res.append((float(cc[i]/np.sqrt((B**2).sum())),round(s,4),round(ang,2),sh))
res.sort(reverse=True)
for r in res[:6]: print(r)
pickle.dump(dict(best=res[0],cx=cx,cy=cy,X0=X0,Y0=Y0,R=R),open('in/best5.pkl','wb'))
