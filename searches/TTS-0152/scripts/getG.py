import sys, pandas as pd, numpy as np
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/dayone')
import bulk_dr4 as b
from concurrent.futures import ThreadPoolExecutor
s=pd.read_parquet('astro_p30.parquet'); s=s[s.di<2]
ids=[int(x) for x in s.source_id]
# group by region to share file reads
reg=b.files_by_region(b.DIRS['all_source_photometry'])
groups={}
for i in ids: groups.setdefault(b.region_of(i>>35,reg),[]).append(i)
def job(g):
    try: return b.read_ranges(b.DIRS['all_source_photometry'],[(i,i) for i in g],['source_id','phot_g_mean_mag','phot_bp_mean_mag','phot_rp_mean_mag'])
    except Exception as e: print('ERR',e,flush=True); return None
with ThreadPoolExecutor(16) as ex: out=[x for x in ex.map(job,groups.values()) if x is not None]
p=pd.concat(out).drop_duplicates('source_id'); print(len(groups),len(p))
s.merge(p,on='source_id',how='left').to_parquet('edgeon_G.parquet')
