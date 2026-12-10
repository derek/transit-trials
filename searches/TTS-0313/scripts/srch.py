"""Search each star (real and upside-down) with the shared toolkit (unchanged).
   cd work && python3 srch.py K N     (K = 0..N-1 parallel slices)"""
import sys, json, os, time, glob
import gates
from transit import pipeline
gates.load('periodic_gates', 12)          # sets the v8 cleaning switch for this process (DIPLO 0.3.0)
from transit.outcome import jsonable
import pandas as pd
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv(os.environ.get('SAMPLE','sample.csv')).ID.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
done = set().union(*[pipeline._done(p) for p in glob.glob('run/search_inv_*.jsonl')])
with open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        if os.path.exists('STOP'): break
        A.write(json.dumps(jsonable(pipeline.search_star(x))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, invert=True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)
