import json,cv2,numpy as np,sys
D=json.load(open('/home/user/phoi-canh-kcn-que-vo/model.json'))
x0,y0,x1,y1=[float(v) for v in sys.argv[1:5]]; sc=float(sys.argv[5])
W,H=int((x1-x0)*sc),int((y1-y0)*sc); im=np.full((H,W,3),255,np.uint8)
C={'road':(60,60,60),'walk':(190,200,210),'median':(40,160,40),'grass':(80,180,90),'belt':(50,120,50),'yard':(170,190,200),'plaza':(180,200,215),'park':(90,90,90),'util':(150,170,180),'water':(180,120,60),'lake':(200,150,60),'conc':(210,210,210),'gravel':(150,160,170),'liner':(30,30,30),'tw1':(80,100,70),'stone':(120,120,120),'turf':(40,200,40),'park0':(100,100,100)}
def tp(r): return np.array([[(r[i]-x0)*sc,(y1-r[i+1])*sc] for i in range(0,len(r),2)],np.int32)
for L in sorted(D['layers'],key=lambda l:l['h']):
    c=C.get(L['k'],(255,0,255))
    cv2.fillPoly(im,[tp(r) for r in L['r']],c)
for b in D['boxes']:
    import math
    a=math.radians(b['a']);cx,cy=b['c'];l,w=b['l']/2,b['w']/2
    pts=[(cx+dx*math.cos(a)-dy*math.sin(a),cy+dx*math.sin(a)+dy*math.cos(a)) for dx,dy in ((-l,-w),(l,-w),(l,w),(-l,w))]
    cv2.fillPoly(im,[tp([v for p in pts for v in p])],(0,0,200) if b['t'] in('gable','multi') else (0,120,255))
for m in D['mk']: cv2.polylines(im,[tp(m)],False,(255,255,255),1)
for l in D['lights']: cv2.circle(im,(int((l[0]-x0)*sc),int((y1-l[1])*sc)),2,(0,255,255),-1)
cv2.imwrite(sys.argv[6],im)
