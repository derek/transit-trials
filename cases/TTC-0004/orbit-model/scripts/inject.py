"""Planted-orbit tests: make fake eclipse times and b values from a known three-star model at the real
dates with the real error bars plus random noise, refit from a start that is NOT the planted answer,
and check the planted outer period, eccentricity and third-star mass come back.
Plants: (A) the best fit itself (3 noise draws), (B) a different orbit (P2 700 d, e2 0.35, m3 0.5),
(C) a longer, rounder orbit (P2 1300 d, e2 0.2, m3 1.0). B and C start from the real best fit."""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit2 import load_data, make_resid, lsq, W
from dyn import predict
best = np.array(json.load(open(W + 'best.json'))); D = load_data(); rng = np.random.default_rng(99)
def fake(p):
    t, b = predict(p, D['kk'], dt=0.05, kind=D['kind'])
    if t is None: return None
    F = dict(D); F['T'] = t + rng.normal(0, 1, len(t)) * D['eT']; F['B'] = p[12] * b[:D['np_']] + rng.normal(0, 1, D['np_']) * D['eB']; return F
def moved(p):
    q = p.copy(); q[5] *= 1.3; q[6] += 15; q[10] += 8; q[11] += 10; return q
plants = [('A1 best fit', best, moved(best)), ('A2 best fit', best, moved(best)), ('A3 best fit', best, moved(best))]
B = best.copy(); B[6] = 700; B[5] = 0.5; e = 0.35; w = np.radians(40); B[8], B[9] = np.sqrt(e) * np.sin(w), np.sqrt(e) * np.cos(w); B[7] = 2900; B[10] = 100; B[11] = 15
C = best.copy(); C[6] = 1300; C[5] = 1.0; e = 0.2; w = np.radians(200); C[8], C[9] = np.sqrt(e) * np.sin(w), np.sqrt(e) * np.cos(w); C[7] = 2500; C[10] = 80; C[11] = -20
plants += [('B 700 d', B, best.copy()), ('C 1300 d', C, best.copy())]
rows = []
for name, truth, start in plants:
    F = fake(truth)
    if F is None: print(name, 'plant invalid'); continue
    q = lsq(make_resid(F, dt=0.05), start, 400); p = q.x
    row = dict(plant=name, chi2=float(2 * q.cost), n=int(len(F['T']) + F['np_']),
               P2_true=truth[6], P2_fit=p[6], e2_true=truth[8] ** 2 + truth[9] ** 2, e2_fit=p[8] ** 2 + p[9] ** 2, m3_true=truth[5], m3_fit=p[5],
               P2_start=start[6], m3_start=start[5])
    rows.append(row); print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}), flush=True)
pd.DataFrame(rows).to_csv(W + 'injection.csv', index=False)
