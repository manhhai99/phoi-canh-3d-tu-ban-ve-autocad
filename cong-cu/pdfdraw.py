import sys,pickle,time,pymupdf
doc=pymupdf.open(sys.argv[1]); pg=doc[0]; t=time.time()
d=pg.get_drawings()
print(len(d),time.time()-t, pg.rect, pg.transformation_matrix, pg.rotation_matrix)
out=[]
for x in d:
    pts=[]
    for it in x['items']:
        if it[0]=='l': pts+= [(it[1].x,it[1].y),(it[2].x,it[2].y)]
        elif it[0]=='c': pts+= [(it[1].x,it[1].y),(it[4].x,it[4].y)]
        elif it[0]=='re': r=it[1]; pts+=[(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1)]
        elif it[0]=='qu': q=it[1]; pts+=[(p.x,p.y) for p in (q.ul,q.ur,q.lr,q.ll)]
    out.append((x.get('color'),x.get('fill'),x.get('width'),x.get('closePath'),pts))
pickle.dump(out,open('pdf/draw.pkl','wb'))
xs=[p[0] for o in out for p in o[4]]; ys=[p[1] for o in out for p in o[4]]
print(min(xs),max(xs),min(ys),max(ys))
