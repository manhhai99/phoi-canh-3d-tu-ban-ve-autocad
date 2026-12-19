import pymupdf,numpy as np,cv2,sys,re
doc=pymupdf.open(sys.argv[1])
print(doc.xref_object(40,compressed=True)[:300])
b=doc.xref_stream(40)
W,H=18864,27931
a=np.frombuffer(b,np.uint8)[:W*H*3].reshape(H,W,3)
cv2.imwrite('pdf2/full.jpg',cv2.cvtColor(a,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92])
s=cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA)
cv2.imwrite('pdf2/small8.jpg',cv2.cvtColor(s,cv2.COLOR_RGB2BGR))
# find CTM for image name in content
for x in doc[0].get_contents():
    c=doc.xref_stream(x)
    for m in re.finditer(rb'([-\d\.]+ [-\d\.]+ [-\d\.]+ [-\d\.]+ [-\d\.]+ [-\d\.]+) cm\s*/(\w+) Do',c):
        if b'Im' in m.group(2) or True:
            print(m.group(1),m.group(2)) if len(c)<10**9 else None
    break
print(doc[0].get_images()[:3])
