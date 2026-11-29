"""TESScut footprint sector list for every candidate pair (no download)."""
import json, time, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
t=pd.read_csv('/root/work3/cand_all.csv').drop_duplicates('TIC')
S=requests.Session()
def one(row):
    for k in range(4):
        try:
            r=S.get('https://mast.stsci.edu/tesscut/api/v0.1/sector',params={'ra':row.RAJ2000,'dec':row.DEJ2000,'radius':'0m'},timeout=60)
            return int(row.TIC), sorted({int(x['sector']) for x in r.json()['results']})
        except Exception as e:
            err=repr(e); time.sleep(5*(k+1))
    return int(row.TIC), 'err '+err
out={}
with ThreadPoolExecutor(8) as ex:
    for i,(tic,s) in enumerate(ex.map(one,[r for _,r in t.iterrows()])):
        out[tic]=s
        if i%200==0: print(i,flush=True)
json.dump(out,open('/root/work3/footprint.json','w')); print('DONE')
