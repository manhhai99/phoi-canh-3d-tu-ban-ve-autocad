import pymupdf, sys, pickle, time
P=sys.argv[1]
doc=pymupdf.open(P); pg=doc[0]
print(pg.rect, pg.rotation, pg.mediabox)
t=time.time()
print(pg.get_image_rects(110, transform=True))
for info in []:
    if info['width']>10000: print('img',info['bbox'],info['transform'],info['width'],info['height'])
d=pg.get_drawings()
print(len(d),'drawings',time.time()-t)
pickle.dump([(x.get('rect'),x.get('items'),x.get('color'),x.get('fill'),x.get('width'),x.get('closePath')) for x in d],open('pdf/draw.pkl','wb'))
