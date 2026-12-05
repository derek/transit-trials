import sys, pandas as pd, pyarrow as pa
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
import rr
L=pd.read_csv('loc.csv',dtype=str)
def one(r):
    sid=int(r.sid); got=None; nb=0
    for f in r.files.split(';'):
        try:
            t,sch,n,ng,nw=rr.rows('Photometry/EpochPhotometry/'+f,[sid])
        except Exception as e:
            print(r.number,f,'ERR',e,flush=True); continue
        nb+=n
        if t is not None: got=t; print(r.number,'found in',f,'bytes',nb,flush=True); break
    if got is None: print(r.number,'NOT FOUND bytes',nb,flush=True); return
    d=got.to_pandas(); d.to_pickle(f'ep_{r.number}.pkl'); print(r.number,list(d.columns)[:12],len(d),flush=True)
with ThreadPoolExecutor(8) as ex: list(ex.map(one,[r for _,r in L.iterrows()]))
