import sys, json, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
tics=[]
for n in ['ncvz','scvz']:
    d=pd.read_csv(f'tier1_{n}.csv.gz'); tics+=d[d.n_spoc_ffi_sectors>0].tic.astype(int).tolist()
res={}
for tic,L,err in lc.lightcurves(tics,'tess-spoc',workers=6):
    res[tic]= {'sectors':list(map(int,L.sectors))} if L is not None else {'error':err}
    print(tic, res[tic] if err else len(res[tic]['sectors']), flush=True)
json.dump(res,open('warm_spoc.json','w'))
print('DONE', len(tics), sum('sectors' in v for v in res.values()))
