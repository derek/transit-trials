""" TTS-0252 (re-run of old flatness-only discards on DIPLO 0.15.0): copied from TTS-0215 (itself from TTS-0149), gate file v8 -> v11, sample column tic.
NASA leftovers batch 3 (TTS-0149; copied from TTS-0137): pipeline.search_star's recipe (full period range, 0.5-400 d), real and
upside-down, with periodic_gates_v11's cleaning switched on by gates.load. Toolkit unchanged.
  cd work && python3 ../scripts/srch.py K N"""
import sys, json, os, time, glob
import gates
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
gates.load('periodic_gates', 11)          # sets the v11 cleaning switch for this process
k, n = int(sys.argv[1]), int(sys.argv[2])
t = pd.read_csv(os.environ.get('SAMPLE', 'sample.csv')).tic.astype(int).tolist()[k::n]
os.makedirs('run', exist_ok=True)
done = set().union(*[pipeline._done(p) for p in glob.glob('run/search_inv_*.jsonl')])
with open(f'run/search_{k}.jsonl', 'a') as A, open(f'run/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(pipeline.search_star(x, False))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)
