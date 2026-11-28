import pandas as pd,numpy as np
from astroquery.mast import Catalogs
from concurrent.futures import ThreadPoolExecutor
g=pd.read_csv('tic_secs.csv'); ids=g[g.nsec>=10].tic.astype(int).values
ch=[ids[i:i+1000] for i in range(0,len(ids),1000)]
cols=['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx']
def q(c):
    err=None
    for k in range(4):
        try:
            r=Catalogs.query_criteria(catalog='Tic',ID=[str(x) for x in c]).to_pandas()
            return r[[x for x in cols if x in r.columns]]
        except Exception as e: err=e
    print('fail',err,flush=True)
with ThreadPoolExecutor(8) as ex: R=[r for r in ex.map(q,ch) if r is not None]
d=pd.concat(R); d.to_csv('tic10.csv',index=False); print(len(d))
