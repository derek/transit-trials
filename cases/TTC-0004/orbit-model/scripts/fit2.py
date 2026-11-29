"""Stage 2: refine with main + second eclipse times + impact parameters, dt 0.1 d.
Usage: fit2.py MODE SEED N OUT.json
  MODE=refine: start from the best stage-1 fits (out/s1_*.json), N of them, plus jittered copies
  MODE=random: N informed random starts with P2 in 700-1100 d
Options: --holdout KMIN (fit only epochs < KMIN), --m1 X --m2 Y (masses), --nob (times only)"""
import os, sys, json, glob, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dyn import *
from fit import LO, HI, SCALE, random_start
from scipy.optimize import least_squares
W = os.environ.get('JIT_WORK', 'work') + '/out/'
KOFF = 74
BPRIOR = (0.755, 0.08)

def arg(name, default=None, cast=float):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default

def load_data(holdout_kmin=None, drop=()):
    p = pd.read_csv(W + 'fit_data.csv'); s = pd.read_csv(W + 'fit_data_sec.csv')
    if holdout_kmin is not None: p = p[p.k < holdout_kmin]; s = s[s.k < holdout_kmin]
    p = p[~p.k.isin(drop)]; s = s[~s.k.isin(drop)]
    kk = np.concatenate([p.k.values, s.k.values]).astype(int) - KOFF
    kind = np.array(['p'] * len(p) + ['s'] * len(s))
    T = np.concatenate([p['T'].values, s['T'].values]); eT = np.concatenate([p.eT_use.values, s.eT_use.values])
    return dict(kk=kk, kind=kind, T=T, eT=eT, B=p.b.values, eB=p.eb_use.values, np_=len(p))

def make_resid(D, dt=0.1, use_b=True, m1=None, m2=None, efac_p=1.0, efac_s=1.0):
    efac = np.where(D['kind'] == 'p', efac_p, efac_s)
    n = len(D['T']) + (D['np_'] + 1 if use_b else 0)
    def r(p):
        if (p[2] ** 2 + p[3] ** 2) > 0.8 or (p[8] ** 2 + p[9] ** 2) > 0.92: return np.full(n, 1e3)
        try: t, b = predict(p, D['kk'], dt=dt, m1=m1, m2=m2, kind=D['kind'])
        except Exception: t = None
        if t is None or not np.all(np.isfinite(t)): return np.full(n, 1e3)
        rt = (D['T'] - t) / (D['eT'] * efac)
        if not use_b: return rt
        # prior on the b scale: model separations use R1 = 1.42 Rsun; the F star's radius is 1.88 +- 0.10 Rsun
        # (TIC 1.82 +- 0.08, Gaia DR3 FLAME 1.94, 1.88-2.00), so scale = 1.42/1.88 = 0.755, +-0.08 allowing for the shape model
        return np.concatenate([rt, (D['B'] - p[12] * b[:D['np_']]) / D['eB'], [(p[12] - BPRIOR[0]) / BPRIOR[1]]])
    return r

def lsq(r, p0, nfev=200):
    p0 = np.clip(p0, LO + 1e-9, HI - 1e-9)
    return least_squares(r, p0, x_scale=SCALE, diff_step=1e-6 * SCALE / np.maximum(np.abs(p0), 1e-3), bounds=(LO, HI), max_nfev=nfev)

if __name__ == '__main__':
    mode, seed, N, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    D = load_data(arg('--holdout', None, int))
    r = make_resid(D, dt=arg('--dt', 0.1), use_b='--nob' not in sys.argv, m1=arg('--m1'), m2=arg('--m2'))
    rng = np.random.default_rng(seed)
    if mode == 'refine':
        S = []
        for f in glob.glob(W + 's1_*.json'): S += [x for x in json.load(open(f)) if 'p' in x]
        S.sort(key=lambda x: x['chi2']); starts = [np.array(x['p']) for x in S[:N]]
        starts += [np.array(x['p']) + rng.normal(0, 1, 13) * SCALE * 5 for x in S[:N]]
    elif mode == 'from':
        starts = [np.array(x) for x in json.load(open(arg('--start', cast=str)))]
    else:
        starts = [random_start(rng, (arg('--P2lo', 700.), arg('--P2hi', 1100.))) for _ in range(N)]
    res = []
    for i, p0 in enumerate(starts):
        t0 = time.time()
        q = lsq(r, p0, nfev=arg('--nfev', 200, int))
        nt = len(D['T'])
        res.append(dict(i=i, chi2=float(2 * q.cost), chi2_p=float(np.sum(q.fun[:nt][D['kind'] == 'p'] ** 2)),
                        chi2_s=float(np.sum(q.fun[:nt][D['kind'] == 's'] ** 2)), chi2_b=float(np.sum(q.fun[nt:] ** 2)),
                        n_p=int((D['kind'] == 'p').sum()), n_s=int((D['kind'] == 's').sum()), p=q.x.tolist(), p0=list(map(float, p0)), sec=time.time() - t0))
        json.dump(res, open(out, 'w'))
        print(i, '%.1f p %.1f s %.1f b %.1f' % (res[-1]['chi2'], res[-1]['chi2_p'], res[-1]['chi2_s'], res[-1]['chi2_b']), 'P2=%.1f e2=%.2f m3=%.2f' % (q.x[6], q.x[8] ** 2 + q.x[9] ** 2, q.x[5]), '%.0fs' % (time.time() - t0), flush=True)
