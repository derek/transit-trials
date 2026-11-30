"""Fetch TESS-SPOC full-frame light curves (fallback QLP) through lccache for the 600 pairs."""
import sys, json, time, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
t=pd.read_csv('/root/work5/targets.csv')
def one(row):
    tic=int(row.TIC); secs=[int(x) for x in str(row.fp_sectors).split(',') if x]
    r={'footprint':secs}
    for src in ('tess-spoc','qlp'):
        err=None
        for k in range(3):
            try:
                d=lc.lightcurve(tic,src,sectors=secs,workers=4); r[src]=list(map(int,d.sectors)); err=None; break
            except Exception as e:
                err=repr(e)[:300]; time.sleep(5*(k+1))
        if err: r[src+'_err']=err
    return tic,r
out={}; t0=time.time()
with ThreadPoolExecutor(6) as ex:
    for i,(tic,r) in enumerate(ex.map(one,[r for _,r in t.iterrows()])):
        out[tic]=r
        if i%25==0:
            print(i,round(time.time()-t0),tic,len(r.get('tess-spoc',[])),len(r.get('qlp',[])),flush=True)
            json.dump(out,open('/root/work5/fetch_status.json','w'))
json.dump(out,open('/root/work5/fetch_status.json','w'))
print('FETCHDONE',round(time.time()-t0))
