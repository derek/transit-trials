"""Search each star (real and upside-down) with the shared toolkit (unchanged).
   cd work && python3 srch.py K N     (K = 0..N-1 parallel slices)"""
import sys, json, os, time, glob
sys.path.insert(0, os.environ['TT_TOOLS'])
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv(os.environ.get('SAMPLE','sample.csv')).ID.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
done = set().union(*[pipeline._done(p) for p in glob.glob('run/search_inv_*.jsonl')])
with open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(pipeline.search_star(x))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, invert=True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)
