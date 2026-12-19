import json,cv2,numpy as np,sys
D=json.load(open('/home/user/phoi-canh-kcn-nam-son-hap-linh/model.json'))
X0,Y0,X1,Y1=[float(v) for v in sys.argv[1:5]];sc=float(sys.argv[5]);out=sys.argv[6]
W,H=int((X1-X0)*sc),int((Y1-Y0)*sc);im=np.full((H,W,3),235,np.uint8)
tp=lambda r:np.array([[(r[i]-X0)*sc,(Y1-r[i+1])*sc] for i in range(0,len(r),2)],np.int32)
C={'road':(90,90,90),'walk':(200,200,200),'median':(80,170,80),'grass':(150,210,150),'belt':(60,150,60),'water':(200,120,40),'lake':(200,120,40),'plaza':(190,200,210),'park':(170,170,170),'util':(200,150,200),'conc':(180,180,180),'gravel':(160,170,180)}
for L in sorted(D['layers'],key=lambda L:L['h']):
  cv2.fillPoly(im,[tp(r) for r in L['r']],C.get(L['k'],(120,200,230)))
for b in D['bld']: cv2.fillPoly(im,[tp(r) for r in b['r']],(60,60,160))
for d in D['decks']:
  for q in d: cv2.circle(im,(int((q[0]-X0)*sc),int((Y1-q[1])*sc)),2,(0,0,255),-1)
for R in D['ranh']: cv2.polylines(im,[tp(R['r'])],True,(255,0,0) if R['g']==1 else (0,0,255),2)
cv2.imwrite(out,im)
