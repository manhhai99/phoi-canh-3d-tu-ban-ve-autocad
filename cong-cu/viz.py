import pickle,numpy as np
from PIL import Image,ImageDraw
d=pickle.load(open('pdf/draw.pkl','rb'))
R=3.0; A=Image.new('RGB',(int(2100/R),int(3400/R)),'white'); dr=ImageDraw.Draw(A)
for o in d:
    p=o[4]; col=tuple(int(255*c) for c in (o[0] or o[1] or (0,0,0)))
    if len(p)>=2: dr.line([(x/R,y/R) for x,y in p],fill=col,width=1)
A.save('pdf/vec.png')
segs=pickle.load(open('in/segs.pkl','rb'))
x0,x1,y0,y1=407734,416282,2334663,2341876; S=8547/1000
B=Image.new('RGB',(1000,int((y1-y0)/S)),'white'); db=ImageDraw.Draw(B)
for p in segs: db.line([((x-x0)/S,(y1-y)/S) for x,y in p],fill='black',width=1)
B.save('pdf/dxf.png')
