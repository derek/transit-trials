"""Least-squares fit of the gravity model (dyn.py) to Jitter's eclipse times and impact parameters,
from many random starting points (multi-start). Usage: fit.py NSTART SEED OUT.json [P2min P2max] [--holdout KMIN]"""
import os, sys, json, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dyn import *
from scipy.optimize import least_squares
W = os.environ.get('JIT_WORK', 'work') + '/out/'
D = pd.read_csv(W + 'fit_data.csv')

def setup(holdout_kmin=None, drop_k=()):
    d = D.copy()
    if holdout_kmin is not None: d = d[d.k < holdout_kmin]
    d = d[~d.k.isin(drop_k)]
    return d.k.values.astype(int) - 74, d['T'].values, d.eT_use.values, d.b.values, d.eb_use.values

LO = np.array([18.20, 2688.0, -0.75, -0.75, 80., 0.02, 60., 0., -0.95, -0.95, 0., -360., 0.3])
HI = np.array([18.45, 2689.2, 0.75, 0.75, 100., 3.0, 4000., 1e5, 0.95, 0.95, 180., 720., 2.0])

def resid_fn(kk, T, eT, B, eB, use_b=True, dt=0.1, m1=None, m2=None):
    def r(p):
        if (p[2] ** 2 + p[3] ** 2) > 0.8 or (p[8] ** 2 + p[9] ** 2) > 0.92: return np.full(len(T) * (2 if use_b else 1), 1e3)
        try:
            t, b = predict(p, kk, dt=dt, m1=m1, m2=m2)
        except Exception:
            t = None
        if t is None or not np.all(np.isfinite(t)): return np.full(len(T) * (2 if use_b else 1), 1e3)
        rt = (T - t) / eT
        if not use_b: return rt
        return np.concatenate([rt, (B - p[12] * b) / eB])
    return r

def random_start(rng, P2r=(70, 3000), informed=True):
    P2 = np.exp(rng.uniform(np.log(P2r[0]), np.log(P2r[1])))
    if informed:   # timing rises (outer periastron?) seen near BTJD 2130, 3030 and 3800
        e1 = rng.uniform(0, 0.35); w1 = rng.uniform(0, 2 * np.pi); e2 = rng.uniform(0.05, 0.75); w2 = rng.uniform(0, 2 * np.pi)
        i1 = rng.uniform(86.5, 88.5); wide = rng.uniform() < 0.3
        return np.array([18.32, 2688.34 + rng.uniform(-0.06, 0.06), np.sqrt(e1) * np.sin(w1), np.sqrt(e1) * np.cos(w1), i1,
                         np.exp(rng.uniform(np.log(0.15), np.log(1.5))), P2, 2130 + rng.normal(0, 60) + P2 * np.round((2700 - 2130) / P2),
                         np.sqrt(e2) * np.sin(w2), np.sqrt(e2) * np.cos(w2),
                         np.degrees(np.arccos(rng.uniform(-1, 1))) if wide else i1 + rng.normal(0, 10),
                         rng.uniform(0, 360) if wide else rng.normal(0, 25), 1.0])
    e1 = rng.uniform(0, 0.35); w1 = rng.uniform(0, 2 * np.pi)
    e2 = rng.uniform(0.05, 0.8); w2 = rng.uniform(0, 2 * np.pi)
    return np.array([18.32, 2688.34 + rng.uniform(-0.06, 0.06), np.sqrt(e1) * np.sin(w1), np.sqrt(e1) * np.cos(w1), rng.uniform(86.5, 88.5),
                     np.exp(rng.uniform(np.log(0.1), np.log(2.0))), P2, 2700 - rng.uniform(0, P2),
                     np.sqrt(e2) * np.sin(w2), np.sqrt(e2) * np.cos(w2), np.degrees(np.arccos(rng.uniform(-1, 1))),
                     rng.uniform(0, 360), 1.0])

SCALE = np.array([1e-3, 2e-3, 0.03, 0.03, 0.2, 0.05, 5., 5., 0.03, 0.03, 2., 2., 0.01])

def fit(p0, r, nfev=120):
    lo = LO.copy(); hi = HI.copy()
    p0 = np.clip(p0, lo + 1e-9, hi - 1e-9)
    q = least_squares(r, p0, x_scale=SCALE, diff_step=1e-6 / np.maximum(np.abs(p0), 1e-3) * SCALE * 1e3 * 1e-3 + 1e-9,
                      bounds=(lo, hi), max_nfev=nfev, method='trf')
    return q

if __name__ == '__main__':
    n = int(sys.argv[1]); seed = int(sys.argv[2]); out = sys.argv[3]
    P2r = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (70, 3000)
    hk = int(sys.argv[sys.argv.index('--holdout') + 1]) if '--holdout' in sys.argv else None
    kk, T, eT, B, eB = setup(hk)
    r = resid_fn(kk, T, eT, B, eB, dt=float(os.environ.get('JIT_DT', 0.2)))
    rng = np.random.default_rng(seed); res = []
    for i in range(n):
        t0 = time.time(); p0 = random_start(rng, P2r)
        try:
            q = fit(p0, r)
            chi2 = float(2 * q.cost)
            res.append(dict(seed=seed, i=i, chi2=chi2, chi2_t=float(np.sum(q.fun[:len(T)] ** 2)), p=q.x.tolist(), p0=p0.tolist(), nfev=int(q.nfev), sec=time.time() - t0))
        except Exception as ex:
            res.append(dict(seed=seed, i=i, err=repr(ex)[:200], p0=p0.tolist()))
        json.dump(res, open(out, 'w'))
        print(i, res[-1].get('chi2'), 'P2=%.1f m3=%.2f' % (res[-1]['p'][6], res[-1]['p'][5]) if 'p' in res[-1] else res[-1].get('err'), '%.0fs' % (time.time() - t0), flush=True)
