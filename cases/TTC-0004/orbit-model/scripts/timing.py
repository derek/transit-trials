"""Time every primary eclipse of Jitter (TIC 167208380) in every TESS pipeline.
Per eclipse: limb-darkened eclipse shape (k, a/R* fixed from shape.py) with free mid-time, impact parameter b
(tracks depth/width changes from the tilting orbit) and a local straight-line baseline.
Window: +-1.2 T14 centred on the eclipse's own previous estimate, 3 passes (process guide step 8).
The first centre comes from the nearest already-timed eclipse, so 2-hour shifts are followed."""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from scipy.optimize import least_squares
sh = json.load(open(WORK + '/out/shape.json')); K, ARS, T14 = sh['k'], sh['ars'], sh['T14']
WIN = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2    # half-window in units of T14

def fit_one(tt, ff, ee, tc0, exp):
    def r(p):
        return (tmodel(tt, p[0], K, ARS, p[1], exp) * (p[2] + p[3] * (tt - tc0)) - ff) / ee
    best = None
    for dt in (-0.04, 0, 0.04):
        for b0 in (0.95, 1.07, 1.15):
            try:
                q = least_squares(r, [tc0 + dt, b0, 1., 0.], bounds=([tc0 - 0.2, 0.5, 0.9, -1], [tc0 + 0.2, 1.38, 1.1, 1]), x_scale=[0.003, 0.02, 1e-3, 1e-3])
            except Exception:
                continue
            if best is None or q.cost < best.cost: best = q
    n = len(tt); c2r = 2 * best.cost / max(n - 4, 1)
    J = best.jac
    try:
        cov = np.linalg.inv(J.T @ J) * max(c2r, 1.)
    except np.linalg.LinAlgError:
        return None
    return best.x, np.sqrt(np.diag(cov)), c2r, n

def run(src):
    t, f, e, s = load(src)
    exp = None
    n_all = np.unique(np.round((t - T00) / P0))
    rows = []
    # first pass centres on linear ephemeris + offset of nearest timed eclipse (sequential walk)
    last_off = 0.
    for k in n_all:
        tcp = T00 + k * P0 + last_off
        res = None
        tc = tcp
        for _pass in range(3):
            w = np.abs(t - tc) < WIN * T14
            if w.sum() < 10: res = None; break
            tt, ff, ee = t[w], f[w], e[w]
            cad = np.median(np.diff(tt)); exp = cad if cad > 0.003 else None
            inn = np.abs(tt - tc) < 0.5 * T14
            # coverage: >=70% of the eclipse and data on both sides
            if inn.sum() < 0.7 * T14 / cad or (tt < tc - 0.6 * T14).sum() < 3 or (tt > tc + 0.6 * T14).sum() < 3:
                res = None; break
            res = fit_one(tt, ff, ee, tc, exp)
            if res is None: break
            tc = res[0][0]
        if res is None: continue
        x, sx, c2r, n = res
        sec = int(np.median(s[np.abs(t - x[0]) < T14]))
        rows.append(dict(src=src, sec=sec, k=int(k), T=x[0], eT=sx[0], b=x[1], eb=sx[1], chi2r=c2r, n=n, cad_min=(exp or 2/1440) * 1440))
        last_off = x[0] - (T00 + k * P0)
    return pd.DataFrame(rows)

out = pd.concat([run(src) for src in ['spoc2min', 'tess-spoc', 'qlp']], ignore_index=True)
out['oc_min'] = (out['T'] - (T00 + out['k'] * P0)) * 1440; out['eT_min'] = out['eT'] * 1440
tag = '' if WIN == 1.2 else '_win%.1f' % WIN
out.to_csv(WORK + '/out/eclipse_times_all%s.csv' % tag, index=False)
print(out.groupby('src').size())
print(out.to_string(max_rows=200))
