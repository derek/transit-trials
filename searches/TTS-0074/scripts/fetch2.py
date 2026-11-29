"""Fetch SPOC 2-min light curves through lccache. MAST's TIC look-up (used by lccache to find
sectors) returned HTTP 500 on 2026-11-28, so the sector list comes from the TESScut footprint
API with the catalogue position (Prsa+2022), and is passed to lc.lightcurve(sectors=...)."""
import sys, json, time, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
t=pd.read_csv('/root/work3/targets.csv').drop_duplicates('TIC')
S=requests.Session()
def one(row):
    tic=int(row.TIC)
    for k in range(4):
        try:
            r=S.get('https://mast.stsci.edu/tesscut/api/v0.1/sector',params={'ra':row.RAJ2000,'dec':row.DEJ2000,'radius':'0m'},timeout=60)
            secs=sorted({int(x['sector']) for x in r.json()['results']}); break
        except Exception as e:
            err=repr(e); time.sleep(5*(k+1))
    else:
        return tic,{'err':'sector list: '+err}
    try:
        d=lc.lightcurve(tic,'spoc2min',sectors=secs,workers=6)
        return tic,{'sectors':list(map(int,d.sectors)),'footprint':secs}
    except Exception as e:
        return tic,{'err':repr(e)[:300],'footprint':secs}
out={}; t0=time.time()
with ThreadPoolExecutor(4) as ex:
    for i,(tic,r) in enumerate(ex.map(one,[r for _,r in t.iterrows()])):
        out[tic]=r
        if i%10==0: print(i,round(time.time()-t0),tic,r.get('err') or len(r['sectors']),flush=True)
json.dump(out,open('/root/work3/fetch_status.json','w'))
print('FETCHDONE',round(time.time()-t0))
