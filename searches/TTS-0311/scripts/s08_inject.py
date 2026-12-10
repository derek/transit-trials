"""Fake-companion test: for each searched star, plant one limb-darkened transit (transit.inject.transit) at Gaia's
SB1 period, random phase, impact parameter uniform 0-0.7, size 1 Jupiter radius (typical of a hot Jupiter or a brown
dwarf) using the TIC radius and mass, then run the same search and the same match rule. Seeded."""
import json, numpy as np, pandas as pd
from multiprocessing import Pool
import gates
from transit import data, periodic, inject
CAL = gates.load('periodic_gates', 11); MASK = dict(CAL['gates'][0]['cut_by']['cuts'])
RJ_RSUN = 0.10045
def job(a):
    tic, P, sig, R, M, seed = a
    rng = np.random.default_rng(seed)
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        R = R if np.isfinite(R) else 1.0; M = M if np.isfinite(M) else 1.0
        a_rs = 215.03 * (M * (P / 365.25) ** 2) ** (1 / 3) / R
        b = rng.uniform(0, 0.7); rp = RJ_RSUN / R
        t0 = float(np.nanmin(L['t'] if isinstance(L, dict) and 't' in L else data_t(L))) + rng.uniform(0, P)
        Li = inject.transit(L, P, t0, rp, a_rs, b)
        r = periodic.search(Li, st, pmin=0.5, pmax=62.0, mask_above=MASK)
        tol = max(3 * sig / P, 0.01)
        hit = [p for p in r['peaks'] if p['sde'] > MASK.get(p['mode'], np.inf) and any(abs(p['P'] / (P * f) - 1) < tol for f in (1, .5, 2))]
        return dict(tic=tic, P=P, rp_rs=rp, depth_ppm=1e6 * rp ** 2, b=b, a_rs=a_rs, found=bool(hit), best_sde=max([p['sde'] for p in hit], default=np.nan))
    except Exception as e:
        return dict(tic=tic, P=P, error=f'{type(e).__name__}: {e}'[:200])
def data_t(L):
    import numpy as np
    for k in ('t', 'time'):
        try: return np.asarray(L[k])
        except Exception: pass
    return np.concatenate([np.asarray(x['t']) for x in L])
if __name__ == '__main__':
    s = pd.read_csv('sample.csv'); s = s[s.tic.notna()]
    num = json.load(open('numbers.json')); bad = {int(x[0]) for x in num['unmeasured_list']}
    args = [(int(r.tic), r.period, r.period_error, r.rad, r.mass, 7000 + i) for i, r in enumerate(s.itertuples()) if int(r.tic) not in bad]
    with Pool(4) as p: rows = p.map(job, args)
    D = pd.DataFrame(rows); D.to_csv('inject.csv', index=False); print(D.to_string())
