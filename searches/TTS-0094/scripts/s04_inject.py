"""Fake single transits: for each of N random sample stars and each planet size (2, 3, 4, 6 Earth radii), plant one
dip at a random time with good data; depth (Rp/R*)^2 with R* from the TIC; duration of a planet on a circular orbit
with period drawn log-uniform 30-400 d and impact parameter uniform 0-0.9 (13 h (P/365)^(1/3) rho^(-1/3) sqrt(1-b^2)).
Then the same single-dip search and gates; A1 asteroid counted as pass (a planted dip has no asteroid) and C1 common
mode p = 1 (a planted dip is on one star only). The SES cutoff is applied later in s05_analyse.py.
   NUMBA_NUM_THREADS=1 python3 searches/TTS-0094/scripts/s04_inject.py N SEED   -> data/run/inject.jsonl"""
import sys, os, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import numpy as np, pandas as pd
from multiprocessing import Pool
from transit import data, single, sgates, inject, known
from transit.outcome import jsonable
CAL = sgates.load(2)
N, SEED = int(sys.argv[1]), int(sys.argv[2])
S = pd.read_csv(os.path.join(HERE, 'data', 'sample.csv')).dropna(subset=['rad', 'mass'])
done = set()
for l in open(os.path.join(HERE, 'data', 'run', 'search_all.jsonl')):
    r = json.loads(l)
    if 'dip' in r:
        done.add(r['tic'])
S = S[S.tic.isin(done)]
rng = np.random.default_rng(SEED)
pick = S.sample(N, random_state=SEED)
jobs = []
for r in pick.itertuples():
    rho = r.mass / r.rad ** 3
    for rp in (2.0, 3.0, 4.0, 6.0):
        P = float(np.exp(rng.uniform(np.log(30), np.log(400)))); b = float(rng.uniform(0, 0.9))
        dur = 13.0 * (P / 365.25) ** (1 / 3) * rho ** (-1 / 3) * np.sqrt(1 - b * b)
        jobs.append(dict(tic=int(r.tic), rp_re=rp, P=P, b=b, depth=float((rp / (109.1 * r.rad)) ** 2),
                         dur_h=float(max(dur, 1.0)), seed=int(rng.integers(1e9))))


def one(j):
    try:
        L = data.load(j['tic']); st = data.star(j['tic'], gaia=False); kn = known.for_star(j['tic'])
    except Exception as e:
        return dict(j, error=f'{type(e).__name__}: {e}')
    tc = inject.random_good_time(L, np.random.default_rng(j['seed']), edge=0.5)
    L2 = inject.single(L, tc, j['dur_h'], j['depth'])
    ev = [e for e in single.search(L2, 1, thr=5.0) if abs(e[0] - tc) < max(0.5, j['dur_h'] / 24)]
    out = dict(j, tc=float(tc), found=bool(ev))
    if ev:
        e = ev[0]; m = single.metrics(L2, e[0], e[1], 1)
        knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
        ch = sgates.evaluate(m, e, st, 1.0, knd, ('OK_PLANTED', []), CAL)
        bad = [c.test for c in ch if c.outcome != 'pass' and c.test != 'SES']
        out.update(ses=e[3], dur_found=e[1], fails=bad, pass_gates=not bad)
    return out


if __name__ == '__main__':
    with Pool(4) as p, open(os.path.join(HERE, 'data', 'run', 'inject.jsonl'), 'w') as fh:
        for x in p.imap_unordered(one, jobs):
            fh.write(json.dumps(jsonable(x)) + '\n'); fh.flush()
    print('planted', len(jobs), flush=True)
