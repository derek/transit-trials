"""USP search (TTS-0146, slice 12): pipeline.search_star's recipe with the period range 0.2-1.0 d (a search argument; toolkit unchanged).
Real and upside-down run on every star.   cd work && python3 srch.py K N"""
import sys, json, os, time, glob, traceback
import gates
from transit import data, periodic, pipeline
gates.load("periodic_gates", 11)          # sets the v8 cleaning switch for this process (DIPLO 0.3.0)
from transit.outcome import jsonable
import pandas as pd
PMIN, PMAX = 0.2, 1.0
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv(os.environ.get('SAMPLE', 'sample.csv')).ID.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
def one(tic, inv):
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        r = periodic.search(L, st, invert=inv, pmin=PMIN, pmax=PMAX); r['tic'] = int(tic); return r
    except data.Unavailable as e: return dict(tic=int(tic), error=f'unavailable: {e}')
    except Exception as e: return dict(tic=int(tic), error=f'{type(e).__name__}: {e}', tb=traceback.format_exc()[-800:])
done = set().union(*[pipeline._done(p) for p in glob.glob('run/search_inv_*.jsonl')])
with open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        if os.path.exists('STOP'): break
        A.write(json.dumps(jsonable(one(x, False))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(one(x, True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)
