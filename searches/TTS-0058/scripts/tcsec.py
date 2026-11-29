"""TESScut sector coverage for a seeded random sample of tier-1 stars (by position; no TIC needed)."""
import sys, json, requests, pandas as pd, concurrent.futures as cf, time
name, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
d = pd.read_csv(f'tier1_{name}.csv.gz').sample(n, random_state=seed)
def one(r):
    for k in range(4):
        try:
            j = requests.get('https://mast.stsci.edu/tesscut/api/v0.1/sector', params=dict(ra=r.ra, dec=r.dec, radius=0), timeout=60).json()
            return dict(source_id=int(r.source_id), G=float(r.phot_g_mean_mag), sectors=sorted({int(x['sector']) for x in j['results']}))
        except Exception as e: err=str(e)[:80]; time.sleep(2*(k+1))
    return dict(source_id=int(r.source_id), G=float(r.phot_g_mean_mag), sectors=None, status='unmeasured: '+err)
with cf.ThreadPoolExecutor(8) as ex: res=list(ex.map(one,[r for _,r in d.iterrows()]))
json.dump(res, open(f'tesscut_sectors_{name}.json','w'))
ok=[r for r in res if r['sectors'] is not None]
import numpy as np
ns=np.array([len(r['sectors']) for r in ok])
def band(lo,hi): return np.array([sum(lo<=s<=hi for s in r['sectors']) for r in ok])
a,b,c=band(1,26),band(27,55),band(56,200)
print(name,'sampled',len(res),'measured',len(ok),'sectors median',np.median(ns),'min',ns.min(),'max',ns.max(),
      'median 30min/10min/200s',np.median(a),np.median(b),np.median(c), 'max sector seen', max(max(r['sectors']) for r in ok if r['sectors']))
