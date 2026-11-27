import sys,pandas as pd,time
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
t=pd.read_csv('sample.csv').ID.astype(int).tolist()
a=time.time(); lc.prefetch_lookups(t)
lc.lightcurves(t,'tess-spoc',workers=12,sector_workers=6,on_error='skip'); print('done',time.time()-a,flush=True)
import os; os._exit(0)
