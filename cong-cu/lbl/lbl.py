# Chú thích tên KCN bám theo camera bay (chiếu 3D -> 2D), + watermark
import re, sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/tmp/claude-0/s/133469750996/scratchpad/wm'); import wm
HTML=os.environ.get('KCN_HTML','/home/user/phoi-canh-3d-tu-ban-ve-autocad/du-an/phoi-canh-vung-kcn/index.html')
s=open(HTML).read(); a=s.index('const FLY=['); b=s.index('];',a)
FLY=[list(map(float,m.split(','))) for m in re.findall(r'\[([-\d.,]+)\]',s[a:b])]
FLY_T=FLY[-1][0]
def cr(a,b,c,d,u):u2=u*u;u3=u2*u;return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u2+(-a+3*b-3*c+d)*u3)
def pose(t):
    t=max(0,min(FLY_T,t));i=0
    while i<len(FLY)-2 and FLY[i+1][0]<=t:i+=1
    k0=FLY[max(0,i-1)];k1=FLY[i];k2=FLY[i+1];k3=FLY[min(len(FLY)-1,i+2)]
    u=(t-k1[0])/(k2[0]-k1[0]);u=u*u*(3-2*u)*.35+u*.65
    return [cr(k0[j],k1[j],k2[j],k3[j],u) for j in range(1,7)]
P=lambda x,y,h:np.array([x,h,-y],float)
W,H=1920,1080; FOV=math.radians(40); TF=math.tan(FOV/2); AS=W/H
LAB=[("KCN Quế Võ",-4115,4077),("KCN Quế Võ mở rộng",-2240,2839),
     ("KCN Quế Võ mở rộng 2 – GĐ1",-427,1161),("KCN Quế Võ mở rộng 2 – GĐ2",-9,27),
     ("KCN Nam Sơn – Hạp Lĩnh",-5462,390),("KCN Nam Sơn – Hạp Lĩnh mở rộng",-3074,759),
     ("Cảng HKQT Gia Bình",5776,-8737),("Nút giao Vành đai 4",-1450,1470),("Núi Rùa",-4475,880),("Sông Đuống",6132,-2873),("Sông Cầu",9468,4628)]
FONT='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
fonts={}
def font(sz):
    if sz not in fonts: fonts[sz]=ImageFont.truetype(FONT,sz)
    return fonts[sz]
def ss(e0,e1,x):x=min(1,max(0,(x-e0)/(e1-e0)));return x*x*(3-2*x)
def project(t):
    v=pose(t);c=P(*v[:3]);tg=P(*v[3:])
    f=tg-c;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f)
    far=7500+1.7*v[2]; out=[]
    for name,x,y in LAB:
        d=P(x,y,0)-c;z=d@f
        if z<50: continue
        px=(d@r/z/(TF*AS)+1)/2*W; py=(1-d@u/z/TF)/2*H; dist=np.linalg.norm(d)
        al=ss(-40,120,px)*ss(W+40,W-120,px)*ss(80,260,py)*ss(H+20,H-140,py)*ss(far*0.95,far*0.7,dist)*ss(250,700,dist)*ss(math.radians(4),math.radians(7),math.atan2(v[2],math.hypot(d[0],d[2])))
        if al>0.01: out.append((dist,name,px,py,al))
    return out
def overlay(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh); placed=[]
    for dist,name,px,py,al in sorted(project(t)):
        sz=int(round(max(22,min(30,30-(dist-1500)/700))))
        F=font(sz); l,tp,rr,bb=F.getbbox(name); tw=rr-l; th=bb-tp
        padx,pady=int(sz*.6),int(sz*.38); bw,bh=tw+2*padx,th+2*pady
        lead=int(sz*2.6); x0=min(max(px-bw/2,12),W-bw-12); y0=py-lead-bh
        for _ in range(8):   # tránh chồng chữ: đẩy nhãn xa hơn lên trên
            hit=[q for q in placed if not(x0+bw<q[0] or x0>q[2] or y0+bh<q[1] or y0>q[3])]
            if not hit: break
            y0=min(q[1] for q in hit)-bh-6
        placed.append((x0,y0,x0+bw,y0+bh))
        A=lambda k:int(k*al)
        ds.rounded_rectangle([x0,y0+3,x0+bw,y0+bh+3],radius=bh/2,fill=(0,0,0,A(90)))
        d.line([(px,py),(px,y0+bh)],fill=(255,255,255,A(200)),width=2)
        d.ellipse([px-5,py-5,px+5,py+5],fill=(255,255,255,A(230)),outline=(40,120,90,A(230)),width=2)
        d.rounded_rectangle([x0,y0,x0+bw,y0+bh],radius=bh/2,fill=(18,32,40,A(150)),outline=(255,255,255,A(110)),width=1)
        d.text((x0+padx-l,y0+pady-tp),name,font=F,fill=(255,255,255,A(245)))
    sh=sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(im); return sh
if __name__=='__main__':
    src,dst,i0,i1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    os.makedirs(dst,exist_ok=True); WM=wm.make(W,H)
    for i in range(i0,i1):
        fn='f%05d.jpg'%i; p=os.path.join(src,fn)
        if not os.path.exists(p): break
        a=Image.open(p).convert('RGBA'); a.alpha_composite(overlay(i/25)); a.alpha_composite(WM)
        a.convert('RGB').save(os.path.join(dst,fn),quality=93)
