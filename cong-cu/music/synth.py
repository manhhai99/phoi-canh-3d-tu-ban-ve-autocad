# Nhạc nền ambient tự tổng hợp (không bản quyền) – piano + pad + bass, có reverb
import numpy as np, sys
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR=44100; DUR=float(sys.argv[1]); OUT=sys.argv[2]
rng=np.random.default_rng(7)
n=int(SR*DUR); L=np.zeros(n); R=np.zeros(n)
f=lambda m:440*2**((m-69)/12)
# vòng hợp âm (MIDI): Cmaj9, Am9, Fmaj7(#11), G6sus
CH=[[48,55,64,67,71,74],[45,52,60,64,67,71],[41,53,57,60,64,69],[43,50,59,62,64,67]]
BAR=8.0
def add(sig,t0,pan):
    i=int(t0*SR); j=min(n,i+len(sig)); s=sig[:j-i]
    L[i:j]+=s*np.cos(pan*np.pi/2); R[i:j]+=s*np.sin(pan*np.pi/2)
def pad(m,d):
    t=np.arange(int(d*SR))/SR; s=0
    for det in(-0.12,0,0.12): s=s+np.sin(2*np.pi*f(m+det/1)*t+rng.random()*6)
    s+=0.3*np.sin(2*np.pi*2*f(m)*t)
    env=np.minimum(1,t/2.5)*np.minimum(1,(d-t)/2.5)
    return s*env*0.035
def piano(m,d=4.0,v=1.0):
    t=np.arange(int(d*SR))/SR; s=0
    for k,a in((1,1),(2,.45),(3,.18),(4,.08)): s=s+a*np.sin(2*np.pi*k*f(m)*t)*np.exp(-t*(1.2+0.9*k))
    return s*np.minimum(1,t/0.006)*0.11*v
nb=int(np.ceil(DUR/BAR))
arp=[0,2,4,5,3,4,2,1]
for b in range(nb):
    c=CH[b%4]; t0=b*BAR
    for m in c[1:5]: add(pad(m,BAR+2.5),t0,0.3+0.4*rng.random())
    add(piano(c[0]-12+12,6,0.9)*0.8,t0,0.5)                      # bass
    if b>=1 and b<nb-1:                                            # piano rải, thưa dần ở cuối
        for k in range(8):
            if rng.random()<0.22: continue
            m=c[arp[k]]+12; add(piano(m,3.5,0.6+0.4*rng.random()),t0+k*1.0+0.03*rng.random(),0.25+0.5*rng.random())
        if b%2==1: add(piano(c[4]+24,4,0.45),t0+6.5,0.7)           # nốt cao điểm xuyết
x=np.stack([L,R])
sos=butter(2,5200,'low',fs=SR,output='sos'); x=sosfilt(sos,x)
# reverb: đáp ứng xung nhiễu tắt dần 3.2 s
ir_t=np.arange(int(3.2*SR))/SR
for ch in range(2):
    ir=rng.standard_normal(len(ir_t))*np.exp(-ir_t*2.2); ir=sosfilt(butter(1,3500,'low',fs=SR,output='sos'),ir)
    ir/=np.sqrt((ir**2).sum())
    x[ch]=0.72*x[ch]+0.5*fftconvolve(x[ch],ir)[:n]
t=np.arange(n)/SR; x*=np.minimum(1,t/3)*np.minimum(1,(DUR-t)/6)
x=x/np.abs(x).max()*0.6
wavfile.write(OUT,SR,(x.T*32767).astype(np.int16))
