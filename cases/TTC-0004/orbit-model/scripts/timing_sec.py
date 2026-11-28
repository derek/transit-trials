"""Time Jitter's shallow second eclipse (the red dwarf passing behind the F star, phase ~0.44),
found in the odd/even + second-dip check. Trapezoid shape (total width, flat-bottom width) from the stacked
2-minute data; per eclipse free mid-time, depth and a straight-line baseline; 3 passes re-centred each time.
Each primary eclipse's own measured time + 0.4385 P gives the first centre."""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from scipy.optimize import least_squares
W = WORK + '/out/'; P = 18.3197; PH = 0.4385
prim = pd.read_csv(W + 'eclipse_times_all.csv')

def trap(t, tc, dep, T14, T23):
    x = np.abs(t - tc); y = np.zeros_like(t)
    y[x <= T23 / 2] = dep
    w = (x > T23 / 2) & (x < T14 / 2); y[w] = dep * (T14 / 2 - x[w]) / ((T14 - T23) / 2)
    return 1 - y

def supersample(fn, t, exp, *a):
    if exp is None: return fn(t, *a)
    o = np.linspace(-0.5, 0.5, 7) * exp
    return np.mean([fn(t + oo, *a) for oo in o], axis=0)

# stacked shape from 2-min data
t, f, e, s = load('spoc2min')
pr = prim[prim.src == 'spoc2min']
X, Y, E = [], [], []
for _, r in pr.iterrows():
    tc = r['T'] + PH * P; w = np.abs(t - tc) < 0.5
    if w.sum() < 300: continue
    o = np.abs(t[w] - tc) > 0.15; c = np.polyfit(t[w][o] - tc, f[w][o], 1)
    X.append(t[w] - tc); Y.append(f[w] / np.polyval(c, t[w] - tc)); E.append(e[w])
X, Y, E = map(np.concatenate, (X, Y, E))
q = least_squares(lambda p: (trap(X, p[0], p[1], p[2], p[3]) - Y) / E, [0, 0.003, 0.18, 0.08], bounds=([-0.1, 0, 0.05, 0], [0.1, 0.02, 0.4, 0.3]))
dt0, DEP, T14, T23 = q.x; T23 = min(T23, T14)
shape = dict(offset_from_guess_d=dt0, depth=DEP, T14=T14, T23=T23, phase=PH + dt0 / P)
print('secondary shape', shape)
json.dump(shape, open(W + 'shape_sec.json', 'w'), indent=1)

rows = []
for src in ['spoc2min', 'tess-spoc', 'qlp']:
    t, f, e, s = load(src)
    for _, r in prim[prim.src == src].iterrows():
        tc = r['T'] + (PH * P + dt0)
        ok = True
        for _p in range(3):
            w = np.abs(t - tc) < 1.6 * T14
            if w.sum() < 10: ok = False; break
            tt, ff, ee = t[w], f[w], e[w]; cad = np.median(np.diff(tt)); exp = cad if cad > 0.003 else None
            inn = np.abs(tt - tc) < 0.5 * T14
            if inn.sum() < 0.7 * T14 / cad or (tt < tc - 0.6 * T14).sum() < 3 or (tt > tc + 0.6 * T14).sum() < 3: ok = False; break
            def res(p): return (supersample(trap, tt, exp, p[0], p[1], T14, T23) * (p[2] + p[3] * (tt - tc)) - ff) / ee
            best = None
            for d0 in (-0.02, 0, 0.02):
                qq = least_squares(res, [tc + d0, DEP, 1, 0], bounds=([tc - 0.08, -0.01, 0.9, -1], [tc + 0.08, 0.02, 1.1, 1]), x_scale=[0.003, 3e-4, 1e-3, 1e-3])
                if best is None or qq.cost < best.cost: best = qq
            c2r = 2 * best.cost / (len(tt) - 4)
            cov = np.linalg.inv(best.jac.T @ best.jac) * max(c2r, 1)
            tc = best.x[0]
        if not ok: continue
        sd = np.sqrt(np.diag(cov))
        rows.append(dict(src=src, k=int(r.k), sec=int(r.sec), T=best.x[0], eT=sd[0], dep=best.x[1], edep=sd[1], chi2r=c2r, n=len(tt),
                         snr=best.x[1] / sd[1], cad_min=(exp or 2 / 1440) * 1440))
o = pd.DataFrame(rows)
o['oc_min'] = (o['T'] - (T00 + o.k * P0 + PH * P0)) * 1440; o['eT_min'] = o.eT * 1440
o.to_csv(W + 'eclipse_times_sec_all.csv', index=False)
print(o.to_string())
