import pickle,ezdxf,numpy as np
from PIL import Image,ImageDraw
d=pickle.load(open('pdf/draw.pkl','rb'))
doc=ezdxf.readfile('in/ktcq.dxf'); msp=doc.modelspace()
segs=[]
for e in msp.query('LWPOLYLINE LINE'):
    if e.dxftype()=='LINE': segs.append([(e.dxf.start.x,e.dxf.start.y),(e.dxf.end.x,e.dxf.end.y)])
    else:
        p=[(q[0],q[1]) for q in e.get_points('xy')]
        if e.closed: p.append(p[0])
        segs.append(p)
pickle.dump(segs,open('in/segs.pkl','wb'))
R=2.0  # pt per pixel
W,H=int(2100/R),int(3400/R)
A=Image.new('L',(W,H)); dr=ImageDraw.Draw(A)
for o in d:
    p=o[4]
    if len(p)>=2: dr.line([(x/R,y/R) for x,y in p],fill=255,width=1)
A=np.asarray(A,dtype=np.float32)/255
cx,cy=411000,2337000
best=None
for s in [0.7056*f for f in (0.98,0.99,1.0,1.01,1.02)]:
  for rot in range(4):
    B=Image.new('L',(W*2,H*2)); db=ImageDraw.Draw(B)
    c,sn=[(1,0),(0,1),(-1,0),(0,-1)][rot]
    for p in segs:
        q=[]
        for x,y in p:
            u=(x-cx)/s; v=-(y-cy)/s   # y down
            u,v=c*u-sn*v, sn*u+c*v
            q.append((u/R+W, v/R+H))
        db.line(q,fill=255,width=1)
    B=np.asarray(B,dtype=np.float32)/255
    F=np.fft.rfft2(B)*np.conj(np.fft.rfft2(A,s=B.shape))
    cc=np.fft.irfft2(F,s=B.shape)
    i=np.unravel_index(np.argmax(cc),cc.shape); val=cc[i]
    print(round(s,4),rot,i,round(float(val),1),flush=True)
    if best is None or val>best[0]: best=(val,s,rot,i)
print('best',best)
pickle.dump(best,open('in/best.pkl','wb'))
