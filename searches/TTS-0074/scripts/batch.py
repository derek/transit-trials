import sys, json, pandas as pd, traceback
from multiprocessing import Pool
sys.path.insert(0,'/root/work3/scripts'); import run_star as R
def f(t):
    try: return R.run(int(t))
    except Exception as e: return {'tic':int(t),'status':'error: '+repr(e)[:200]}
if __name__=='__main__':
    tics=list(R.CAT.index)
    res=[]
    with Pool(4) as p:
        for i,r in enumerate(p.imap_unordered(f,tics)):
            res.append(r)
            if i%20==0: print(i,flush=True); pd.DataFrame(res).to_csv('/root/work3/etv_summary.csv',index=False)
    pd.DataFrame(res).to_csv('/root/work3/etv_summary.csv',index=False); print('BATCHDONE',flush=True)
