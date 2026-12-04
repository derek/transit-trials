import os
import pandas as pd, time, sys, warnings; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv('b15b_sb1_lowmass.csv.gz').sample(frac=1,random_state=4)
ids=[str(x) for x in d.source_id]; B=100
batches=[ids[i:i+B] for i in range(0,len(ids),B)]
t0=time.time(); LIM=float(sys.argv[1])
def job(k):
    if time.time()-t0>LIM or os.path.exists(f"tic_parts/p{k:04d}.csv"): return 0
    for a in range(2):
        try:
            r=Catalogs.query_criteria(catalog='TIC',GAIA=batches[k]).to_pandas()
            r[['ID','GAIA','Tmag','Teff','rad','mass','logg','contratio','ra','dec','objType','disposition']].to_csv(f'tic_parts/p{k:04d}.csv',index=False); return len(r)
        except Exception as e: err=str(e)[:80]
    open('tic_err.log','a').write(f'{k} {err}\n'); return -1
os.makedirs('tic_parts',exist_ok=True)
with ThreadPoolExecutor(12) as ex:
    for k,n in enumerate(ex.map(job,range(len(batches)))):
        pass
        print(k,n,round(time.time()-t0),flush=True)
