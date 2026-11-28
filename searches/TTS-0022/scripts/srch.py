"""Search each star (real and upside-down) with the shared toolkit, on QLP light curves.
   cd data && python3 ../scripts/srch.py K N     (K = 0..N-1 parallel slices)"""
import sys, json, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qlp; qlp.install()
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv('sample.csv').ID.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
done = pipeline._done(f'run/search_inv_{k}.jsonl')
with open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(pipeline.search_star(x))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, invert=True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)
