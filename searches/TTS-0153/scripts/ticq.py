import pandas as pd, numpy as np, warnings, sys, time, os; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
from concurrent.futures import ThreadPoolExecutor
e=pd.read_csv('edgeon_spoc.csv'); e=e[e.A>0.21]
ids=sorted(e.tic.astype(int).unique()); N=int(sys.argv[1]) if len(sys.argv)>1 else len(ids); ids=ids[:N]
ch=[ids[i:i+500] for i in range(0,len(ids),500)]
cols=['ID','Tmag','GAIAmag','Teff','logg','rad','mass','lumclass','gaiabp','gaiarp','d','contratio','disposition']
def job(c):
    for k in range(4):
        try:
            t=Catalogs.query_criteria(catalog='Tic',ID=[int(x) for x in c]).to_pandas()
            return t[[x for x in cols if x in t]]
        except Exception as ex: err=ex; time.sleep(5)
    print('FAIL',err); return pd.DataFrame({'ID':c,'status':'UNMEASURED'})
t0=time.time()
with ThreadPoolExecutor(6) as ex: out=pd.concat(ex.map(job,ch))
print(len(out),time.time()-t0); out.to_csv('ticinfo.csv',index=False)
