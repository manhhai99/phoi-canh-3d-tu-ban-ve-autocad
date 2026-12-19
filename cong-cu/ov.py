import pickle,sys
sys.path.insert(0,'.')
from geo import *
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
im=Image.open('pdf/img-001-18297.png'); f=8
sm=im.reduce(f); sm.save('pdf/bg_r8.jpg',quality=90)
dr=ImageDraw.Draw(sm)
segs=pickle.load(open('in/segs.pkl','rb'))
for p in segs:
    dr.line([tuple(c/f for c in dxf2img(x,y)) for x,y in p],fill=(255,0,0),width=1)
sm.save('pdf/overlay.jpg',quality=85)
print(sm.size)
