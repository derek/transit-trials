import pandas as pd, etv, json
from multiprocessing import Pool
def f(t):
    try: return etv.run(t)
    except Exception as e: return {'tic':t,'err':str(e)}
if __name__=='__main__':
    tics=list(etv.CAT.index.unique())
    res=[]
    with Pool(4) as p:
        for i,r in enumerate(p.imap_unordered(f,tics)):
            if r: res.append(r)
            if i%20==0: print(i,flush=True); pd.DataFrame(res).to_csv('etv_summary.csv',index=False)
    pd.DataFrame(res).to_csv('etv_summary.csv',index=False); print('BATCHDONE')
