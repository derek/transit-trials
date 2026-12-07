"""TTS-0226 TESS search of the 40 few-dip Gaia stars with no rhythm assumed (queue Q-0109). Copied from TTS-0223/scripts/srch.py
(pipeline.search_star: full default period range, real and upside-down, periodic_gates_v10 cleaning switched on by gates.load);
light curves through tools/hunt_kit.py (TESS-SPOC, else QLP, else our TESScut curve in data/tesscut_lc).
  cd work && python3 ../scripts/srch.py K N"""
import sys, json, os, time, glob
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
import gates
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
gates.load('periodic_gates', 10)
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv('sample.csv').tic.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
done = set().union(*[pipeline._done(p) for p in glob.glob('run/search_inv_*.jsonl')])
with hk.loader_for_pipeline('data/tesscut_lc'), open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        try:
            A.write(json.dumps(jsonable(pipeline.search_star(x, False))) + '\n'); A.flush()
            B.write(json.dumps(jsonable(pipeline.search_star(x, True))) + '\n'); B.flush()
        except Exception as e:
            print('ERR', x, type(e).__name__, e, flush=True)
        print(k, i, len(t), x, time.strftime('%H:%M:%S'), flush=True)
