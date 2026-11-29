import sys, json, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/root/work3/scripts'); import null as N
n=int(sys.argv[1]); outf=sys.argv[2]; tics=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
def f(t):
    try: return N.run(t,n)
    except Exception as e: return [{'tic':t,'err':repr(e)[:200]}]
if __name__=='__main__':
    S=pd.read_csv('/root/work3/etv_summary.csv')
    if tics is None: tics=list(S[S.status=='timed'].tic)
    rows=[]
    with Pool(4) as p:
        for i,r in enumerate(p.imap_unordered(f,tics)):
            rows+=r
            if i%20==0: print(i,flush=True); pd.DataFrame(rows).to_csv(outf,index=False)
    pd.DataFrame(rows).to_csv(outf,index=False); print('NULLDONE',flush=True)
