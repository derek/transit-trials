"""Fake transits at Gaia's orbit: on every searched star plant ONE dip of a Jupiter-size object (depth (R_Jup/R*)^2, R* from
the TIC, else the main-sequence radius of step s01b) lasting as long as Gaia's orbit says a central-ish crossing lasts (median
duration of the transiting draws of the more likely conjunction), at a random time with good data. Then the same single-dip
search and frozen gates. A planted dip has no asteroid, no sky dip and is on one star only, so A1 and S1 count as pass and
the common-mode p is 1; the known-object gates (K0, K1) are skipped (they judge the star, not the dip). The SES cutoff is
applied in s07.     python s06_inject.py SEED   -> run/inject.jsonl   (run in the work folder)"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from multiprocessing import Pool
from transit import data, single, sgates, inject
from transit.outcome import jsonable
from s03_search import load_any
CAL = sgates.load(5); RJ = 0.10045
SEED = int(sys.argv[1])
S = pd.read_parquet('sample_tic.parquet')
ok = set()
for f in glob.glob('run/search_*.jsonl'):
    for l in open(f):
        r = json.loads(l)
        if 'dip' in r: ok.add(r['tic'])
S = S[S.tic.isin(ok)]
rng = np.random.default_rng(SEED); jobs = []
for r in S.itertuples():
    R = r.rad if np.isfinite(r.rad) and r.rad > 0 else r.R_ms
    c = 'A' if r.pgeo_A >= r.pgeo_B else 'B'
    dur = float(np.clip(getattr(r, 't14_' + c) * R / r.R_ms, 2.0, 80.0))
    jobs.append(dict(tic=int(r.tic), depth=float((RJ / R) ** 2), dur_h=dur, R=float(R), Tmag=float(r.Tmag), seed=int(rng.integers(1e9))))


def one(j):
    try:
        L, src = load_any(j['tic']); st = data.star(j['tic'], gaia=False)
    except Exception as e:
        return dict(j, error=f'{type(e).__name__}: {e}')
    tc = inject.random_good_time(L, np.random.default_rng(j['seed']), edge=0.5)
    L2 = inject.single(L, tc, j['dur_h'], j['depth'])
    ev = [e for e in single.search(L2, 1, thr=5.0) if abs(e[0] - tc) < max(0.5, j['dur_h'] / 24)]
    out = dict(j, tc=float(tc), source=src, found=bool(ev))
    if ev:
        e = ev[0]; m = dict(single.metrics(L2, e[0], e[1], 1), sky_z=0.0)
        ch = sgates.evaluate(m, e, st, 1.0, dict(host=False, tce_epoch=False), ('OK_PLANTED', []), CAL)
        bad = [c.test for c in ch if c.outcome != 'pass' and c.test != 'SES']
        out.update(ses=e[3], dur_found=e[1], fails=bad, pass_gates=not bad)
    return out


if __name__ == '__main__':
    with Pool(4) as p, open('run/inject.jsonl', 'w') as fh:
        for x in p.imap_unordered(one, jobs):
            fh.write(json.dumps(jsonable(x)) + '\n'); fh.flush()
    print('planted', len(jobs), flush=True)
