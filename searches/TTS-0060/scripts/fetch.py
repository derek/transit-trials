import sys, pandas as pd, json, time
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
t=pd.read_csv('/root/work2/targets.csv'); tics=sorted(t.TIC.unique())
lc.prefetch_lookups(tics)
out={}
t0=time.time()
for i,(tic,d,err) in enumerate(lc.lightcurves(tics,'spoc2min',workers=6)):
    out[int(tic)]= {'err':str(err)} if err else {'sectors':list(map(int,d.sectors))}
    if i%20==0: print(i, time.time()-t0, flush=True)
json.dump(out,open('/root/work2/fetch_status.json','w'))
print('FETCHDONE')
