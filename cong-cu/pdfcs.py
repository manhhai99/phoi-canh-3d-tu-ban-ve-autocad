import pymupdf, sys, re
doc=pymupdf.open(sys.argv[1]); pg=doc[0]
print(doc.xref_object(pg.xref)[:800])
for x in pg.get_contents():
    s=doc.xref_stream(x); print('stream',x,len(s))
    for m in re.finditer(rb'/(\w+)\s+Do',s):
        a=max(0,m.start()-300); print(s[a:m.end()][-300:])
    print(s[:400])
print(pg.get_images()[:3])
