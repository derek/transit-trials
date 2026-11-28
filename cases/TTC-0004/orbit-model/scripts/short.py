"""Short outer periods (90-450 d): random starts limited to rounder orbits (e2 <= 0.3) and lighter third stars
(0.05-0.8 Msun), so that most starts are stable; the broad search lost most of its starts here.
Usage: short.py SEED N OUT.json"""
import os
import sys, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit2 import load_data, make_resid, lsq
from fit import random_start
from dyn import stability
seed, N, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
D = load_data(); r = make_resid(D, dt=0.2); rng = np.random.default_rng(seed); res = []; tried = 0
while len(res) < N and tried < 50 * N:
    tried += 1
    p0 = random_start(rng, (90, 450), informed=False)
    e2 = rng.uniform(0, 0.3); w2 = rng.uniform(0, 2 * np.pi); p0[8], p0[9] = np.sqrt(e2) * np.sin(w2), np.sqrt(e2) * np.cos(w2)
    p0[5] = np.exp(rng.uniform(np.log(0.05), np.log(0.8)))
    if stability(p0) < 1 or r(p0)[0] >= 999: continue
    t0 = time.time(); q = lsq(r, p0, 150)
    res.append(dict(chi2=float(2 * q.cost), p=q.x.tolist(), p0=p0.tolist(), tried=tried))
    json.dump(res, open(out, 'w')); print(len(res), '%.1f P2=%.1f e2=%.2f m3=%.2f start P2=%.0f %.0fs' % (res[-1]['chi2'], q.x[6], q.x[8] ** 2 + q.x[9] ** 2, q.x[5], p0[6], time.time() - t0), flush=True)
