"""Search each unlisted Gaia candidate star (real and upside-down) with the shared toolkit.
   cd data && python3 ../scripts/srch.py K N [--qlp] [--tics a,b,c]
TESS-SPOC first; stars without one are re-run with --qlp (QLP adapter, scripts/qlp.py)."""
import sys, json, os, time
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transit import pipeline
from transit.outcome import jsonable
import pandas as pd
k, n = int(sys.argv[1]), int(sys.argv[2])
tag = 'spoc'
if '--qlp' in sys.argv:
    import qlp; qlp.install(); tag = 'qlp' if qlp.FLUX == 'kspsap_flux' else 'qlp_' + qlp.FLUX
t = pd.read_csv('unlisted.csv').ID.astype(int).tolist()
if '--tics' in sys.argv:
    t = [int(x) for x in sys.argv[sys.argv.index('--tics') + 1].split(',')]
t = t[k::n]
os.makedirs(f'run_{tag}', exist_ok=True)
done = pipeline._done(f'run_{tag}/search_inv_{k}.jsonl')
with open(f'run_{tag}/search_{k}.jsonl', 'a') as A, open(f'run_{tag}/search_inv_{k}.jsonl', 'a') as B:
    for i, x in enumerate(t):
        if x in done: continue
        A.write(json.dumps(jsonable(pipeline.search_star(x))) + '\n'); A.flush()
        B.write(json.dumps(jsonable(pipeline.search_star(x, invert=True))) + '\n'); B.flush()
        print(k, i, len(t), time.strftime('%H:%M:%S'), flush=True)
