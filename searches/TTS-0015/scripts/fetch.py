import sys,time,json; sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
import pandas as pd
tics=[int(x) for x in pd.read_csv(sys.argv[1]).ID]
out=open(sys.argv[2],'a'); t=time.time(); n=0
for tic,L,err in lc.lightcurves(tics,'tess-spoc',workers=16):
    n+=1
    out.write(json.dumps({'tic':tic,'err':None if err is None else repr(err)[:200],'nsec':None if L is None else len(L.sectors)})+'\n'); out.flush()
    if n%500==0: print(n,time.time()-t,flush=True)
