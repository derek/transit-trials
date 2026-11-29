"""Fetch SPOC 2-min light curves through lccache for the sweep sample, using the TESScut
footprint sector list saved in targets.csv (fp_sectors), so MAST's TIC look-up is not needed."""
import sys, json, time, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
t=pd.read_csv('/root/work3/targets.csv')
def one(row):
    tic=int(row.TIC); secs=[int(x) for x in str(row.fp_sectors).split(',') if x]
    for k in range(3):
        try:
            d=lc.lightcurve(tic,'spoc2min',sectors=secs,workers=4)
            return tic,{'sectors':list(map(int,d.sectors)),'footprint':secs}
        except Exception as e:
            err=repr(e)[:300]; time.sleep(5*(k+1))
    return tic,{'err':err,'footprint':secs}
out={}; t0=time.time()
with ThreadPoolExecutor(6) as ex:
    for i,(tic,r) in enumerate(ex.map(one,[r for _,r in t.iterrows()])):
        out[tic]=r
        if i%50==0:
            print(i,round(time.time()-t0),tic,r.get('err') or len(r['sectors']),flush=True)
            json.dump(out,open('/root/work3/fetch_status.json','w'))
json.dump(out,open('/root/work3/fetch_status.json','w'))
print('FETCHDONE',round(time.time()-t0))
