# Tải ảnh Sentinel-2 L2A (TCI, 10 m, AWS sentinel-cogs, miễn phí - Copernicus) cho vùng thiếu ảnh,
# chuyển về hệ local VN-2000 TM-3 107° (world = E-411180, N-2336910), cân màu theo ảnh GE hồ sơ,
# ghép mềm, cắt tile 2048 px (4 m/px) thay tilesLo, vá các ô m_* còn màu nền xám.
# Dùng: python3 s2_nen.py <thư mục dự án vùng> [scene]   (mặc định S2B_48QXJ_20261128_0_L2A)
import sys,os,json,numpy as np,cv2,rasterio,pyproj
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
from rasterio.windows import from_bounds
from PIL import Image
md=sys.argv[1].rstrip('/')+'/';n=sys.argv[2] if len(sys.argv)>2 else 'S2B_48QXJ_20261128_0_L2A'
yy,mm=n.split('_')[2][:4],str(int(n.split('_')[2][4:6]))
url=f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/Q/XJ/{yy}/{mm}/{n}/TCI.tif'
vn=pyproj.CRS.from_proj4("+proj=tmerc +lat_0=0 +lon_0=107 +k=0.9999 +x_0=500000 +y_0=0 +ellps=WGS84 +towgs84=-191.90441429,-39.30318279,-111.45032835,-0.00928836,0.01975479,-0.00427372,0.252906278 +units=m +no_defs")
X0,X1,Y0,Y1,R=-14000,18000,-16500,10000,4.0;W,H=int((X1-X0)/R),int((Y1-Y0)/R)
t=pyproj.Transformer.from_crs(vn,"EPSG:32648",always_xy=True)
P=[t.transform(x+411180,y+2336910) for x in (X0,X1) for y in (Y0,Y1)]
bb=(min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P))
with rasterio.open(url) as r:
    w=from_bounds(*bb,r.transform);a=r.read(window=w,boundless=True);tr=r.window_transform(w)
S=np.zeros((3,H,W),np.uint8)
reproject(a,S,src_transform=tr,src_crs='EPSG:32648',dst_transform=Affine(R,0,X0+411180,0,-R,Y1+2336910),dst_crs=vn.to_wkt(),resampling=Resampling.lanczos)
S=S.transpose(1,2,0).copy()
D=json.load(open(md+'model.json'))
G=np.zeros((H,W,3),np.uint8);V=np.zeros((H,W),np.uint8)
for tl in [x for x in D['tilesLo'] if not x['f'].startswith('sat/s_')]+D['tiles']:
    c=tl['c'];im=np.array(Image.open(md+tl['f']).convert('RGB'))
    x0,x1,y1,y0=c[0][0],c[1][0],c[0][1],c[2][1];w_,h_=int(round((x1-x0)/R)),int(round((y1-y0)/R))
    im=cv2.resize(im,(w_,h_),interpolation=cv2.INTER_AREA);v=(np.abs(im.astype(int)-[150,160,151]).sum(2)>12).astype(np.uint8)
    i,j=int(round((Y1-y1)/R)),int(round((x0-X0)/R));G[i:i+h_,j:j+w_][v>0]=im[v>0];V[i:i+h_,j:j+w_]|=v
Sl=cv2.cvtColor(S,cv2.COLOR_RGB2LAB);Gl=cv2.cvtColor(G,cv2.COLOR_RGB2LAB);m=V>0
for c in range(3):
    s=Sl[...,c][m];g=Gl[...,c][m]
    hs=np.bincount(s,minlength=256).cumsum()/s.size;hg=np.bincount(g,minlength=256).cumsum()/g.size
    Sl[...,c]=np.interp(hs,hg,np.arange(256)).clip(0,255).astype(np.uint8)[Sl[...,c]]
Sm=cv2.cvtColor(Sl,cv2.COLOR_LAB2RGB);Sm=cv2.addWeighted(Sm,1.6,cv2.GaussianBlur(Sm,(0,0),2.0),-0.6,0)
al=np.clip(cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)*R/200.0,0,1)[...,None]
C=(G*al+Sm*(1-al)).astype(np.uint8)
edge=np.concatenate([C[:40].reshape(-1,3),C[-40:].reshape(-1,3),C[:,:40].reshape(-1,3),C[:,-40:].reshape(-1,3)]).mean(0)*0.92
yy_,xx_=np.mgrid[0:H,0:W];d=np.minimum(np.minimum(yy_,H-1-yy_),np.minimum(xx_,W-1-xx_))*R
a2=np.clip(d/1200,0,1)[...,None];Cf=(C*a2+edge*(1-a2)).astype(np.uint8)
T=2048;lo=[]
for r in range((H+T-1)//T):
    for c in range((W+T-1)//T):
        tile=Cf[r*T:(r+1)*T,c*T:(c+1)*T];h_,w_=tile.shape[:2];x0=X0+c*T*R;y1=Y1-r*T*R
        f=f'sat/s_{r}_{c}.jpg';cv2.imwrite(md+f,cv2.cvtColor(tile,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
        lo.append(dict(f=f,c=[[x0,y1],[x0+w_*R,y1],[x0+w_*R,y1-h_*R],[x0,y1-h_*R]]))
for tl in D['tilesLo']:
    if not tl['f'].startswith('sat/s_') and os.path.exists(md+tl['f']):os.remove(md+tl['f'])
D['tilesLo']=lo
for tl in D['tiles']:
    im=cv2.imread(md+tl['f']);v=(np.abs(im[...,::-1].astype(int)-[150,160,151]).sum(2)<=12)
    v=cv2.dilate(cv2.morphologyEx(v.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8))
    if v.mean()<0.003:continue
    c=tl['c'];x0,x1,y1,y0=c[0][0],c[1][0],c[0][1],c[2][1]
    i0,j0,i1,j1=int(round((Y1-y1)/R)),int(round((x0-X0)/R)),int(round((Y1-y0)/R)),int(round((x1-X0)/R))
    sub=cv2.resize(C[i0:i1,j0:j1],(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)[...,::-1]
    a3=np.maximum(cv2.GaussianBlur(v.astype(np.float32),(0,0),6),v)[...,None]
    cv2.imwrite(md+tl['f'],(im*(1-a3)+sub*a3).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
D['farColor']='#%02x%02x%02x'%tuple(edge.astype(int))
# có ảnh thật -> bỏ lớp tô màu sử dụng đất, cây giả lập và mảng nước lớn (sông) của lớp quy hoạch
Q=D.get('qhv')
if Q:
    from shapely.geometry import Polygon
    for k in ['lu_res','lu_grn','lu_agr','lu_pub','lu_cem','lu_kt']:Q['qh'].pop(k,None)
    Q['trees']=[];Q['tscale']=[]
    def keep(s):
        p=Polygon(list(zip(s[0][::2],s[0][1::2]))).buffer(0);return p.area<=150000 and p.length**2/max(p.area,1)<=45
    Q['qh']['water']=[s for s in Q['qh'].get('water',[]) if keep(s)]
json.dump(D,open(md+'model.json','w'),separators=(',',':'))
print('xong',len(lo),'tile')
