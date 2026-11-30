"""Per star: TESS-SPOC light curve (shared cache, lccache via transit.data) -> toolkit single-dip search
(tools/transit/single.py, 2-15 h boxes, SES > 5), real (dips) and upside-down (bumps = the null), identical steps.
   NUMBA_NUM_THREADS=1 python3 searches/TTS-0084/scripts/s02_search.py K N   -> data/run/search_K.jsonl"""
import sys, os, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import numpy as np, pandas as pd
from transit import data, single
from transit.outcome import jsonable
k, n = int(sys.argv[1]), int(sys.argv[2])
S = pd.read_csv(os.path.join(HERE, 'data', 'sample.csv')).iloc[k::n]
os.makedirs(os.path.join(HERE, 'data', 'run'), exist_ok=True)
out = os.path.join(HERE, 'data', 'run', f'search_{k}.jsonl')
done = {json.loads(l)['tic'] for l in open(out)} if os.path.exists(out) else set()
with open(out, 'a') as fh:
    for r in S.itertuples():
        tic = int(r.tic)
        if tic in done:
            continue
        rec = dict(tic=tic)
        try:
            L = data.load(tic)
            g = data.good(L)
            rec['sectors'] = sorted(int(s) for s in np.unique(L['s'][g]))
            rec['cams'] = {int(s): int(L['cam'][L['s'] == s][0]) for s in rec['sectors']}
            rec['n_good'] = int(g.sum())
            rec['dip'] = single.search(L, 1, thr=5.0)
            rec['inv'] = single.search(L, -1, thr=5.0)
        except data.Unavailable as e:
            rec['unmeasured'] = str(e)
        except Exception as e:
            rec['error'] = f'{type(e).__name__}: {e}'
        fh.write(json.dumps(jsonable(rec)) + '\n'); fh.flush()
print('done', k, flush=True)
