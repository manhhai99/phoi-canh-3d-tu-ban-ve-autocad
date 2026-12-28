import pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc,fsspec,json
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
fs=fsspec.filesystem('https',client_kwargs={'trust_env':True})
X0,X1,Y0,Y1=106.03,106.30,21.00,21.20
T=[]
for k,rg in json.load(open('rg.json')):
    f=pq.ParquetFile(fs.open(B+k,block_size=2**22))
    t=f.read_row_groups(rg,columns=['id','geometry','bbox','height','num_floors','class','subtype','sources'])
    b=t['bbox'].combine_chunks()
    m=pc.and_(pc.and_(pc.greater(b.field('xmin'),X0),pc.less(b.field('xmax'),X1)),pc.and_(pc.greater(b.field('ymin'),Y0),pc.less(b.field('ymax'),Y1)))
    t=t.filter(m);print(k[-60:],t.num_rows);T.append(t)
t=pa.concat_tables(T)
src=[s[0]['dataset'] if s else None for s in t['sources'].to_pylist()]
t=t.drop(['sources','bbox']).append_column('src',pa.array(src))
pq.write_table(t,'bld.parquet');print(t.num_rows)
import collections;print(collections.Counter(src))
