"""Planted different orbits, found from scratch: fake data from plant B (700 d) or C (1300 d), then the same
multi-start recipe used on the real data (random starts, outer period 300-2000 d, periastron guess placed at the
fake data's own largest timing jump). Usage: inject_ms.py B|C SEED N OUT.json"""
import os
import sys, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit2 import load_data, make_resid, lsq, W
from fit import random_start
from dyn import predict
which, seed, N, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
best = np.array(json.load(open(W + 'best.json'))); D = load_data(); rng0 = np.random.default_rng(99)
B = best.copy(); B[6] = 700; B[5] = 0.5; e = 0.35; w = np.radians(40); B[8], B[9] = np.sqrt(e) * np.sin(w), np.sqrt(e) * np.cos(w); B[7] = 2900; B[10] = 100; B[11] = 15
C = best.copy(); C[6] = 1300; C[5] = 1.0; e = 0.2; w = np.radians(200); C[8], C[9] = np.sqrt(e) * np.sin(w), np.sqrt(e) * np.cos(w); C[7] = 2500; C[10] = 80; C[11] = -20
truth = B if which == 'B' else C
t, b = predict(truth, D['kk'], dt=0.05, kind=D['kind'])
F = dict(D); F['T'] = t + rng0.normal(0, 1, len(t)) * D['eT']; F['B'] = truth[12] * b[:D['np_']] + rng0.normal(0, 1, D['np_']) * D['eB']
# anchor: largest jump between consecutive main eclipses in the fake times
pm = F['kind'] == 'p'; kk = F['kk'][pm]; tt = F['T'][pm]; o = np.argsort(kk); kk, tt = kk[o], tt[o]
oc = tt - np.polyval(np.polyfit(kk, tt, 1), kk); slope = np.diff(oc) / np.diff(kk); j = np.argmax(slope); anchor = 0.5 * (tt[j] + tt[j + 1])
r = make_resid(F, dt=0.2); rng = np.random.default_rng(seed); res = []
for i in range(N):
    p0 = random_start(rng, (300, 2000), informed=True); p0[7] = anchor + rng.normal(0, 60) + p0[6] * np.round((2700 - anchor) / p0[6])
    q = lsq(r, p0, 150)
    res.append(dict(plant=which, chi2=float(2 * q.cost), P2=q.x[6], e2=q.x[8] ** 2 + q.x[9] ** 2, m3=q.x[5], P2_true=truth[6], m3_true=truth[5], anchor=anchor, p=q.x.tolist()))
    json.dump(res, open(out, 'w')); print(i, '%.1f P2=%.1f e2=%.2f m3=%.2f' % (res[-1]['chi2'], q.x[6], res[-1]['e2'], q.x[5]), flush=True)
