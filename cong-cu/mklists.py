import re,json,unicodedata,sys
def slug(s):
    s=s.replace('Đ','D').replace('đ','d'); s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')
P={'qv':'/home/user/phoi-canh-kcn-que-vo-qvmr','qm2':'/home/user/phoi-canh-kcn-que-vo','ns':'/home/user/phoi-canh-kcn-nam-son-hap-linh','vung':'/home/user/phoi-canh-vung-kcn'}
for k,d in P.items():
    s=open(d+'/index.html').read(); a=s.index('const VIEWS={'); b=s.index('};',a)
    V=re.findall(r"'([^']+)':\[([-\d., ]+)\]",s[a:b])
    L=[dict(n=f'{i+1:02d}-{slug(n)}',v=[float(x) for x in v.split(',')]) for i,(n,v) in enumerate(V)]
    n=len(L)
    L.append(dict(n=f'{n+1:02d}-hoang-hon-toan-canh',v=L[0]['v'],l='Hoàng hôn'))
    L.append(dict(n=f'{n+2:02d}-buoi-sang-{slug(V[1][0])}',v=L[1]['v'],l='Buổi sáng'))
    json.dump(L,open(f'list_{k}.json','w'),ensure_ascii=False)
    print(k,len(L),[x['n'] for x in L])
