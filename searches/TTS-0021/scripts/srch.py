"""USP search: tools/transit periodic.search over 0.2-1.0 d (pmin/pmax are search arguments, no toolkit change).
Real and upside-down (null) run on every star.  python3 srch.py K N"""
import sys,json,os,time,traceback
sys.path.insert(0,'/home/user/transit-trial/tools')
from transit import data, periodic, pipeline
from transit.outcome import jsonable
import pandas as pd
PMIN,PMAX=0.2,1.0
k,n=int(sys.argv[1]),int(sys.argv[2])
t=pd.read_csv('slice1.csv').ID.astype(int).tolist()[k::n]
os.makedirs('run',exist_ok=True)
def one(tic,inv):
    try:
        L=data.load(tic); st=data.star(tic,gaia=False)
        r=periodic.search(L,st,invert=inv,pmin=PMIN,pmax=PMAX); r['tic']=int(tic); return r
    except data.Unavailable as e: return dict(tic=int(tic),error=f'unavailable: {e}')
    except Exception as e: return dict(tic=int(tic),error=f'{type(e).__name__}: {e}',tb=traceback.format_exc()[-800:])
done=pipeline._done(f'run/search_inv_{k}.jsonl')
with open(f'run/search_{k}.jsonl','a') as A, open(f'run/search_inv_{k}.jsonl','a') as B:
    for i,x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(one(x,False)))+'\n'); A.flush()
        B.write(json.dumps(jsonable(one(x,True)))+'\n'); B.flush()
        print(k,i,len(t),time.strftime('%H:%M:%S'),flush=True)
