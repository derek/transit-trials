import sys, pandas as pd, numpy as np
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/dayone')
import bulk_dr4 as b
from concurrent.futures import ThreadPoolExecutor
D='Variability/VariEclipsingBinary'
s=pd.read_parquet('tilt_G.parquet'); s=s[(s.phot_g_mean_mag>=10.65)&(s.phot_g_mean_mag<=11.53)]
print('tilt 80-86 (or 94-100), G 10.65-11.53:',len(s))
ids=[int(x) for x in s.source_id]
reg=b.files_by_region(D)
groups={}
for i in ids: groups.setdefault(b.region_of(i>>35,reg),[]).append(i)
def job(g):
    try: return b.read_ranges(D,[(i,i) for i in g],['source_id'])
    except Exception as e: print('ERR',e,flush=True); return None
with ThreadPoolExecutor(16) as ex: out=[x for x in ex.map(job,groups.values())]
print('failed groups',sum(o is None for o in out))
e=pd.concat([o for o in out if o is not None]); eb=set(e.source_id.astype('int64'))
s['gaia_eb']=s.source_id.astype('int64').isin(eb); print('Gaia-listed EBs',s.gaia_eb.sum())
s.to_parquet('tilt_slice_pool.parquet')
