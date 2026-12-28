import json,pickle,numpy as np,sys
from shapely.geometry import box
from shapely import affinity
S=json.load(open(sys.argv[1]));out=[]
for e in S:
    g=e['g'];x0,y1,s=e['crop'];th=e.get('rot',0.0);t=np.radians(abs(th))
    for b in e['b']:
        px0,py0,px1,py1=b[:4];h=b[4] if len(b)>4 else None
        X0=x0+px0/s;X1=x0+px1/s;Y1=y1-py0/s;Y0=y1-py1/s
        cx,cy=(X0+X1)/2,(Y0+Y1)/2;Bx,By=X1-X0,Y1-Y0
        if t>0.01 and e.get('aabb',True):
            c,sn=np.cos(t),np.sin(t);d=c*c-sn*sn
            L=(Bx*c-By*sn)/d;W=(By*c-Bx*sn)/d
            if L<5 or W<5:L,W=Bx*c,By*c
        else:L,W=Bx,By
        r=affinity.rotate(box(cx-L/2,cy-W/2,cx+L/2,cy+W/2),th,origin=(cx,cy))
        out.append(dict(g=g,geom=r,src='man',h=h,nf=None))
pickle.dump(out,open(sys.argv[2],'wb'));print(len(out))
