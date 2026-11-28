import sys,json,os,time
sys.path.insert(0,'/home/user/transit-trial/tools')
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
k,n=int(sys.argv[1]),int(sys.argv[2])
t=pd.read_csv('slice2_130.csv').ID.astype(int).tolist()[k::n]
os.makedirs('run',exist_ok=True)
for inv,name in ((False,f'run/search_{k}.jsonl'),(True,f'run/search_inv_{k}.jsonl')):
    pass
done=pipeline._done(f'run/search_inv_{k}.jsonl')
with open(f'run/search_{k}.jsonl','a') as A, open(f'run/search_inv_{k}.jsonl','a') as B:
    for i,x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(pipeline.search_star(x)))+'\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x,invert=True)))+'\n'); B.flush()
        print(k,i,len(t),time.strftime('%H:%M:%S'),flush=True)
