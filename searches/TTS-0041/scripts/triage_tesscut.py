"""Triage (periodic_gates_v6) for the stars searched on home-made TESScut light curves (s05_tesscut.py):
same as triage.py, but data.load returns the saved cutout light curve.  python3 scripts/triage_tesscut.py"""
import json, os, sys
sys.path.insert(0, '/home/user/transit-trial/tools')
import numpy as np, gates
from transit import pipeline, data
from transit.outcome import jsonable
CAL = gates.load('periodic_gates', 6)
R = 'data/run_tesscut'
def load(tic, *a, **k):
    z = np.load(f'{R}/lc_{int(tic)}.npz'); return {k: z[k] for k in z.files}
data.load = load
for inv, src, out in ((True, 'search_inv_0.jsonl', 'triage_inv.jsonl'), (False, 'search_0.jsonl', 'triage.jsonl')):
    with open(f'{R}/{out}', 'w') as fh:
        for l in open(f'{R}/{src}'):
            rec = json.loads(l)
            try:
                rows = pipeline.triage_star(rec, CAL, invert=inv, sde_floor=8.0)
            except Exception as e:
                rows = [dict(tic=rec['tic'], invert=inv, error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]
            for r in rows:
                fh.write(json.dumps(jsonable(r)) + '\n')
    print(out, flush=True)
