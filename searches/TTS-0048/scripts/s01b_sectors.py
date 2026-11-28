"""TESScut sector look-up (which full-frame sectors cover each star), from catalogue RA/Dec."""
import pandas as pd, requests, json, time, os
from concurrent.futures import ThreadPoolExecutor
m=pd.read_csv('no2m_all.csv')
S=requests.Session()
def one(r):
    for k in range(4):
        try:
            x=S.get('https://mast.stsci.edu/tesscut/api/v0.1/sector',params=dict(ra=r.RA_ICRS,dec=r.DE_ICRS,radius='0m'),timeout=60)
            x.raise_for_status(); return r.TIC, sorted({int(e['sector']) for e in x.json()['results']}), None
        except Exception as e: err=repr(e)[:200]; time.sleep(2*(k+1))
    return r.TIC, None, err
t0=time.time()
with ThreadPoolExecutor(16) as ex: res=list(ex.map(one, m.itertuples()))
rows=[dict(tic=t, ffi_sectors=(','.join(map(str,s)) if s is not None else ''), err=e) for t,s,e in res]
pd.DataFrame(rows).to_csv('ffi_sectors.csv',index=False)
print('done',time.time()-t0, sum(r['err'] is not None for r in rows))
