import pymupdf, sys, re
doc=pymupdf.open(sys.argv[1]); pg=doc[0]
names=[i for i in pg.get_images(full=True) if i[0]==110]; print(names)
nm=names[0][7].encode()
s=doc.xref_stream(5)
i=s.find(b'/'+nm+b' Do'); print(i, s[max(0,i-400):i+20])
print('head',s[:300])
# global cm near start
print(re.findall(rb'[-\d. ]+ cm',s[:5000])[:5])
