import sys, time, json; sys.path.insert(0,'/mnt/project-files/shared-data')
import pandas as pd, lccache as lc
c=pd.read_csv('/mnt/project-files/discovery-third-bodies/cvz_targets.csv')
tics=[int(x) for x in c.tess_id]
lc.prefetch_lookups(tics+[53820968,64143368])
err={}
t0=time.time(); n=0
for tic,d,e in lc.lightcurves(tics,'spoc2min',workers=6):
    n+=1
    if e: err[tic]=str(e)[:200]
    if n%20==0: print(n, time.time()-t0, flush=True)
for tic in [53820968,64143368]:
    try: lc.lightcurve(tic,'tess-spoc')
    except Exception as e: err[tic]=str(e)[:200]
json.dump(err,open('fetch_errors.json','w'),indent=1)
print('done',n,len(err),time.time()-t0)
