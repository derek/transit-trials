"""Re-check of the outer-orbit period for the three strongest TTS-0074 triples (29 Nov 2026).

The sweep's fit (fit_ltte.run_raw) searches 30 trial periods and polishes the best one within
-20%/+25%. For NLTT 51361 a fit with the period held at 322 days (the sine-wave period from the
timing step) gave a far better match (chi2r 1.5) than the published 230 days (chi2r 11.2), so the
coarse grid had stopped in the wrong valley. This script scans 160 trial periods from 100 days to
1.5 times the data span with the period held fixed at each, then frees and polishes the best.
Pair masses for the minimum third-star mass come from data/light_check.json (best three-star model).
Usage: python3 period_scan.py   -> data/period_scan.json
"""
import json, numpy as np
from multiprocessing import Pool
import fit_ltte as f
_bq = f.brentq
def _safe_brentq(*a, **k):
    try: return _bq(*a, **k)
    except ValueError: return float('nan')   # third star heavier than 100 Suns at this trial period: no minimum mass
f.brentq = _safe_brentq
HERE = __file__.rsplit('/scripts/', 1)[0]
LC = json.load(open(f'{HERE}/data/light_check.json'))['stars']
TICS = (470124714, 418292424, 427240420)
def m12(t):
    b = LC[str(t)]['three_stars']; return b['m1'] + b['m2']
def one(args):
    t, P = args
    r = f.run_raw(t, m12=m12(t), fixP=P)
    return t, P, r['chi2r_scaled_from'], r
if __name__ == '__main__':
    jobs = []
    for t in TICS:
        T, *_ = f.series_raw(t); span = T.max() - T.min()
        jobs += [(t, float(P)) for P in np.exp(np.linspace(np.log(100), np.log(1.5 * span), 160))]
    with Pool(4) as p:
        res = p.map(one, jobs, chunksize=4)
    out = {}
    for t in TICS:
        rr = sorted([r for r in res if r[0] == t], key=lambda r: r[1])
        P = np.array([r[1] for r in rr]); c = np.array([r[2] for r in rr])
        i = int(np.argmin(c))
        out[str(t)] = dict(grid_P=P.round(2).tolist(), grid_chi2r=c.round(3).tolist(), best_grid_P=float(P[i]),
                           best_grid=rr[i][3],
                           second_valley=None)
        # the best period more than 15% away from the best one, to show how unique the answer is
        far = np.abs(np.log(P / P[i])) > np.log(1.15)
        j = int(np.flatnonzero(far)[np.argmin(c[far])])
        out[str(t)]['second_valley'] = dict(P=float(P[j]), chi2r=float(c[j]))
        print(t, 'best', round(P[i], 1), round(c[i], 3), 'next valley', round(P[j], 1), round(c[j], 3))
    json.dump(out, open(f'{HERE}/data/period_scan.json', 'w'), indent=1)
