"""Fake transiting companions: for N random stars with TESS-SPOC data, plant one dip of a Jupiter-size
(1 R_J) or Saturn-size (0.75 R_J) companion at a random time with good data, with the star's own central-transit
duration for the Gaia orbit (coverage.csv; impact parameter uniform 0-0.9 shortens it), then run the same
single-dip search and gates (A1 asteroid skipped: a planted dip has no asteroid; counted as pass).
   cd data && python3 ../scripts/s07_inject.py N SEED     -> run/inject.jsonl"""
import sys, os, json
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import numpy as np, pandas as pd
from multiprocessing import Pool
from transit import data, single, sgates, inject, known
from transit.outcome import jsonable
CAL = sgates.load(2)
CUT = {'short': 30.93, 'long': 11.03}
N, SEED = int(sys.argv[1]), int(sys.argv[2])
C = pd.read_csv('coverage.csv'); C = C[C.measured & np.isfinite(C.depth_1rj)]
rng = np.random.default_rng(SEED)
pick = C.sample(N, random_state=SEED)
jobs = []
for r in pick.itertuples():
    size = rng.choice([1.0, 0.75]); b = rng.uniform(0, 0.9)
    jobs.append(dict(tic=int(r.tic), r_rj=float(size), b=float(b), depth=float(min(r.depth_1rj * size ** 2, 0.5)),
                     dur_h=float(max(min(r.dur_h * np.sqrt(1 - b * b), 30), 1.0)), seed=int(rng.integers(1e9))))

def one(j):
    L = data.load(j['tic']); st = data.star(j['tic'], gaia=False); kn = known.for_star(j['tic'])
    tc = inject.random_good_time(L, np.random.default_rng(j['seed']), edge=0.5)
    L2 = inject.single(L, tc, j['dur_h'], j['depth'])
    ev = [e for e in single.search(L2, 1, thr=5.0) if abs(e[0] - tc) < max(0.5, j['dur_h'] / 24)]
    out = dict(j, tc=float(tc), found=bool(ev))
    if ev:
        e = ev[0]; m = single.metrics(L2, e[0], e[1], 1)
        knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
        ch = sgates.evaluate(m, e, st, 1.0, knd, ('OK_PLANTED', []), CAL)   # common mode: a planted dip is on one star only
        bad = [c.test for c in ch if c.outcome != 'pass']
        out.update(ses=e[3], dur_found=e[1], fails=bad, passed=not bad)
    return out

if __name__ == '__main__':
    with Pool(4) as p, open('run/inject.jsonl', 'w') as fh:
        for x in p.imap_unordered(one, jobs):
            fh.write(json.dumps(jsonable(x)) + '\n')
    R = [json.loads(l) for l in open('run/inject.jsonl')]
    print('planted', len(R), 'found', sum(r['found'] for r in R), 'passed', sum(r.get('passed', False) for r in R))
