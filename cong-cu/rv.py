import pickle,cv2,numpy as np,sys
D1,D2=pickle.load(open('in/sdd.pkl','rb'))
cols={'V_GT PHAN CÁH':(0,0,255),'V_GT_long duong':(0,0,0),'V_GT_He duong':(0,150,0),'V_GT_Tim duong':(255,0,0),'HTKT_GT_Longduong':(0,0,0),'HTKT_GT_Timduong':(255,0,0),'Dgnhua':(200,0,200),'HTKT_GT_CHI GIOI XAY DUNG':(200,200,0),'L-Viahe 156':(0,128,255),'QH_DAT_Cayxanhchuyendung':(0,180,0)}
x0,y0,x1,y1=[float(v) for v in sys.argv[1:5]]; sc=float(sys.argv[5])
W,H=int((x1-x0)*sc),int((y1-y0)*sc)
im=np.full((H,W,3),255,np.uint8)
for D in (D1,D2):
    for k,c in cols.items():
        for pts in D['L'].get(k,[]):
            a=np.array([[(x-x0)*sc,(y1-y)*sc] for x,y in pts],np.int32)
            cv2.polylines(im,[a],False,c,1)
cv2.imwrite(sys.argv[6],im)
