import sys,json,time
sys.path.insert(0,'/root/work3/scripts'); sys.path.insert(0,'/mnt/project-files/shared-data')
import run_star as R, pandas as pd
from concurrent.futures import ThreadPoolExecutor
t=pd.read_csv('/root/work3/targets.csv'); 
tics=[int(x) for x in sys.argv[1:]]
def one(tic):
    t0=time.time()
    try:
        r=R.run(tic); r['sec']=round(time.time()-t0); return tic,r
    except Exception as e: return tic,{'status':'error '+repr(e)[:200]}
with ThreadPoolExecutor(4) as ex:
    for tic,r in ex.map(one,tics):
        print(tic,r.get('status'),r.get('nsec'),r.get('sec'),flush=True); json.dump(r,open(f'/root/work3/res_{tic}.json','w'),default=float)
