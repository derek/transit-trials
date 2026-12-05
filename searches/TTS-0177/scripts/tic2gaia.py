import pandas as pd, numpy as np, sys
from astroquery.mast import Catalogs
s=pd.read_csv('sample.csv'); out=[]
ids=list(s.tic)
from concurrent.futures import ThreadPoolExecutor
def q(ch):
    for t in range(3):
        try:
            r=Catalogs.query_criteria(catalog='TIC',ID=ch).to_pandas()
            return r[['ID','GAIA','ra','dec','Tmag','pmRA','pmDEC','plx','GAIAmag']]
        except Exception as e: err=e
    print('fail',err); return None
chs=[ids[i:i+300] for i in range(0,len(ids),300)]
with ThreadPoolExecutor(4) as ex: res=list(ex.map(q,chs))
r=pd.concat([x for x in res if x is not None]); r.to_csv('tic_info.csv',index=False); print(len(r), r.GAIA.notna().sum())
