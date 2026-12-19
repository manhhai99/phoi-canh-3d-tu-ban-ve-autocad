import pickle,ezdxf,math
def area(p):
    return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
d=pickle.load(open('pdf/draw.pkl','rb'))
doc=ezdxf.readfile('in/ktcq.dxf'); msp=doc.modelspace()
ranh=[e for e in msp.query('LWPOLYLINE[layer=="V_Ranh gioi QH"]')][0]
rp=[(p[0],p[1]) for p in ranh.get_points('xy')]
print('dxf ranh verts',len(rp),'area',area(rp))
xs=[p[0] for p in rp]; ys=[p[1] for p in rp]; print('bbox',min(xs),max(xs),min(ys),max(ys))
pickle.dump(rp,open('in/ranh.pkl','wb'))
c=[]
for i,o in enumerate(d):
    p=o[4]
    if len(p)<6: continue
    xs=[q[0] for q in p]; ys=[q[1] for q in p]
    w=max(xs)-min(xs); h=max(ys)-min(ys)
    if w*h>500000: c.append((w*h,i,len(p),round(w),round(h),o[0],o[1],o[2]))
c.sort(reverse=True)
for x in c[:40]: print(x)
