import sys, pandas as pd, numpy as np
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/dayone')
import bulk_dr4 as b
from concurrent.futures import ThreadPoolExecutor
s=pd.read_parquet('tilt_slice_pool.parquet'); s=s[~s.gaia_eb].reset_index(drop=True)
print('pool after dropping Gaia EBs',len(s))
s=s.sample(n=160,random_state=169).reset_index(drop=True)   # seeded random 160, brightness-matched pool
D=b.DIRS['all_source_astrometry']; reg=b.files_by_region(D); groups={}
for i in s.source_id.astype(int): groups.setdefault(b.region_of(i>>35,reg),[]).append(i)
def job(g): return b.read_ranges(D,[(i,i) for i in g],['source_id','pmra','pmdec','ra','dec'])
with ThreadPoolExecutor(16) as ex: out=list(ex.map(job,groups.values()))
p=pd.concat(out).drop_duplicates('source_id').rename(columns={'ra':'ra_a','dec':'dec_a'})
s=s.merge(p,on='source_id',how='left'); print(s[['pmra','pmdec']].isna().sum().to_dict())
s.to_parquet('cands_all.parquet'); s.to_csv('slice_h169.csv',index=False)
print(s[['period','di','phot_g_mean_mag']].describe().to_string())
