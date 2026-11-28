import sys, json, os, pandas as pd
from multiprocessing import Pool
sys.path.insert(0,'/root/work2/scripts'); import inject as I
j=pd.read_csv('/root/work2/etv_with_null.csv').set_index('tic')
def f(t):
    o=f'/root/work2/inject/{t}.json'
    if os.path.exists(o): return t
    r=j.loc[t]
    try: res=I.run(t, float(r.p_A_sin), float(r.p_P_sin))
    except Exception as e: res={'err':repr(e)[:200]}
    json.dump(res,open(o,'w'),default=float); return t
if __name__=='__main__':
    os.makedirs('/root/work2/inject',exist_ok=True)
    tics=[int(x) for x in sys.argv[1].split(',')]
    with Pool(4) as p:
        for t in p.imap_unordered(f,tics,chunksize=1): print('done',t,flush=True)
    print('INJDONE')
