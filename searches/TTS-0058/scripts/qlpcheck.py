"""For a seeded random sample of tier-1 stars, find the TIC id (3" MAST cone), then ask the shared cache
which TESS products exist: TESS-SPOC FFI, QLP FFI, and TESScut sectors. Outages are 'unmeasured'."""
import sys, json, numpy as np, pandas as pd, concurrent.futures as cf
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
from astroquery.mast import Catalogs
name, n, glo, ghi, seed = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
d = pd.read_csv(f'tier1_{name}.csv.gz')
s = d[(d.phot_g_mean_mag>=glo)&(d.phot_g_mean_mag<ghi)].sample(n, random_state=seed)
def one(r):
    out = dict(source_id=int(r.source_id), G=r.phot_g_mean_mag)
    try:
        t = Catalogs.query_region(f'{r.ra} {r.dec}', radius=0.001, catalog='TIC').to_pandas()
        t['gaia'] = pd.to_numeric(t.GAIA, errors='coerce')
        t = t[(t.objType=='STAR')]
        t = t.iloc[(np.abs(t.GAIAmag - r.phot_g_mean_mag)).argsort()] if len(t) else t
        if not len(t): out['tic']=None; out['status']='no TIC within 3.6"'; return out
        tic = int(t.ID.iloc[0]); out['tic']=tic; out['Tmag']=float(t.Tmag.iloc[0])
    except Exception as e:
        out['status']='unmeasured: TIC '+str(e)[:60]; return out
    for src in ['tess-spoc','qlp']:
        try:
            L = lc.lightcurve(tic, src); out[src] = list(map(int, L.sectors)) if L is not None else []
        except Exception as e:
            msg=str(e)
            out[src] = 'unmeasured: '+msg[:60] if isinstance(e, lc.FetchError) else ('none: '+msg[:60])
    try: out['ffi_sectors'] = list(map(int, lc.sectors_observed(tic)))
    except Exception as e: out['ffi_sectors'] = 'unmeasured: '+str(e)[:60]
    return out
with cf.ThreadPoolExecutor(6) as ex:
    res = list(ex.map(one, [r for _, r in s.iterrows()]))
json.dump(res, open(f'qlp_{name}_{glo}.json','w'), indent=1)
for r in res: print(r)
