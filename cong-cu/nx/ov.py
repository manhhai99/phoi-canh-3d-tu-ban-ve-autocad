import pyarrow.parquet as pq,fsspec,re,urllib.request,concurrent.futures as cf,json,sys
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
P='release/2026-12-16.0/theme=buildings/type=building/'
keys=[];tok=''
while True:
    u=B+'?list-type=2&prefix='+P+(('&continuation-token='+urllib.parse.quote(tok)) if tok else '')
    s=urllib.request.urlopen(u).read().decode();keys+=re.findall(r'<Key>([^<]*)</Key>',s)
    m=re.search(r'<NextContinuationToken>([^<]*)<',s)
    if not m:break
    tok=m.group(1)
print(len(keys))
fs=fsspec.filesystem('https',client_kwargs={'trust_env':True})
X0,X1,Y0,Y1=106.03,106.30,21.00,21.20
def chk(k):
    try:
        f=pq.ParquetFile(fs.open(B+k,block_size=2**20));md=f.metadata;sch=f.schema_arrow
        names=[md.schema.column(i).path for i in range(md.num_columns)]
        ix={n:names.index('bbox.'+n) for n in ['xmin','xmax','ymin','ymax']}
        rg=[]
        for i in range(md.num_row_groups):
            r=md.row_group(i);st={n:r.column(j).statistics for n,j in ix.items()}
            if st['xmin'].min<=X1 and st['xmax'].max>=X0 and st['ymin'].min<=Y1 and st['ymax'].max>=Y0:rg.append(i)
        return k,rg
    except Exception as e:return k,str(e)
with cf.ThreadPoolExecutor(24) as ex:R=list(ex.map(chk,keys))
R=[r for r in R if r[1]]
json.dump(R,open('rg.json','w'));print(R[:10],len(R))
