import sys, json, os, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/root/work3/scripts'); import fit_ltte as F
os.makedirs('/root/work3/fits',exist_ok=True)
def f(t):
    o=f'/root/work3/fits/{t}.json'
    if os.path.exists(o): return
    try: r=F.run_raw(t)
    except Exception as e: r={'tic':t,'err':repr(e)[:200]}
    json.dump(r,open(o,'w'),default=float)
if __name__=='__main__':
    R=pd.read_csv('/root/work3/ceiling_result.csv'); tics=list(R[R.pass5x].tic)
    with Pool(4) as p: list(p.imap_unordered(f,tics))
    print('FITDONE')
