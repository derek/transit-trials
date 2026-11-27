"""Repeating-dip gates (calibration/periodic_gates_v6.yaml) on every peak of the Gaia-window search
(P_gaia +- 3 sigma): the strongest peak per star (by BLS power), real and upside-down, through the toolkit's pipeline.triage_star.
   cd data && python3 ../scripts/s04_window_gates.py     -> run/window_triage.jsonl"""
import sys, os, json, glob
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
from multiprocessing import Pool
import gates
from transit import pipeline
from transit.outcome import jsonable
CAL = gates.load('periodic_gates', 6)
R = {}
for f in sorted(glob.glob('run/search_*.jsonl')):
    for l in open(f):
        r = json.loads(l); R[r['tic']] = r
TOP = lambda ps: [max(ps, key=lambda p: p['power'])]       # strongest peak in the window (by BLS power) per star and sign
OUT = 'run/window_triage.jsonl'
done = set()
if os.path.exists(OUT):                                      # resume: keep finished (star, sign) pairs
    good = []
    for l in open(OUT):
        try:
            x = json.loads(l); good.append(l); done.add((x['tic'], x['invert']))
        except ValueError:
            pass
    open(OUT, 'w').writelines(good)
# Only peaks above the 90th percentile of the upside-down powers are gated (archive look-ups made gating every
# peak take ~8 jobs/min). Same floor for real and upside-down, so the gated null cutoff is taken on the same footing.
import numpy as np
FLOOR = float(np.percentile([TOP(r['per_inv'])[0]['power'] for r in R.values() if r.get('per_inv')], 90))
print('power floor', FLOOR, flush=True)
jobs = [(dict(tic=t, peaks=TOP(r[k])), inv) for t, r in R.items() for k, inv in (('per', False), ('per_inv', True))
        if r.get(k) and (t, inv) not in done and TOP(r[k])[0]['power'] > FLOOR]

def one(a):
    rec, inv = a
    try:
        return pipeline.triage_star(rec, CAL, invert=inv)
    except Exception as e:
        return [dict(tic=rec['tic'], invert=inv, error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]

if __name__ == '__main__':
    with Pool(8) as p, open(OUT, 'a') as fh:
        for rows in p.imap_unordered(one, jobs):
            for x in rows:
                fh.write(json.dumps(jsonable(x)) + '\n')
    print('triaged', len(jobs), flush=True)
