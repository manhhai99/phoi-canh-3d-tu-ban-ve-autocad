import pickle,numpy as np
from PIL import Image,ImageDraw,ImageFilter
d=pickle.load(open('pdf/draw.pkl','rb'))
segs=pickle.load(open('in/segs.pkl','rb'))
bx0,bx1,by0,by1=410159-200,412209+200,2336222-200,2337599+200
segs=[p for p in segs if all(bx0<x<bx1 and by0<y<by1 for x,y in p)]
print(len(segs))
R=3.0; W,H=int(2100/R),int(3400/R)
A=Image.new('L',(W,H)); dr=ImageDraw.Draw(A)
for o in d:
    if len(o[4])>=2: dr.line([(x/R,y/R) for x,y in o[4]],fill=255)
A=np.asarray(A.filter(ImageFilter.GaussianBlur(2)),dtype=np.float32); A-=A.mean()
cx,cy=(bx0+bx1)/2,(by0+by1)/2
res=[]
for s in np.arange(0.60,0.82,0.01):
  for rot in range(4):
    B=Image.new('L',(W*2,H*2)); db=ImageDraw.Draw(B)
    c,sn=[(1,0),(0,1),(-1,0),(0,-1)][rot]
    for p in segs:
        q=[]
        for x,y in p:
            u=(x-cx)/s; v=-(y-cy)/s; u,v=c*u-sn*v, sn*u+c*v
            q.append((u/R+W, v/R+H))
        db.line(q,fill=255)
    B=np.asarray(B.filter(ImageFilter.GaussianBlur(2)),dtype=np.float32)
    nb=np.sqrt((B**2).sum())
    cc=np.fft.irfft2(np.fft.rfft2(B)*np.conj(np.fft.rfft2(A,s=B.shape)),s=B.shape)
    i=np.unravel_index(np.argmax(cc),cc.shape)
    res.append((float(cc[i]/nb),round(s,3),rot,i))
res.sort(reverse=True)
for r in res[:8]: print(r)
pickle.dump((res[0],cx,cy,R,W,H),open('in/best3.pkl','wb'))
