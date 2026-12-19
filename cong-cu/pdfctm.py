import sys,re,pymupdf
doc=pymupdf.open(sys.argv[1]); s=doc.xref_stream(5)
def mul(a,b):  # a then b (PDF: new = cm x CTM)
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3], a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]
ctm=[1,0,0,1,0,0]; st=[]
tok=re.compile(rb'(?:(-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) cm)|(?<![\w/])(q|Q)(?=\s)|/X18058 Do')
for m in tok.finditer(s):
    g=m.group(0)
    if g==b'q': st.append(ctm[:])
    elif g==b'Q': ctm=st.pop()
    elif g.endswith(b'Do'): print('image CTM',ctm); break
    else: ctm=mul([float(m.group(i)) for i in range(1,7)],ctm)
