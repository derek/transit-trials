"""Broad multi-start search over outer periods 70-3000 days (log-uniform), random orientation, using
main + second eclipse times and b. Usage: broad.py SEED N OUT.json"""
import os
import sys, json, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit2 import load_data, make_resid, lsq
from fit import random_start
seed, N, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
D = load_data(); r = make_resid(D, dt=0.2); rng = np.random.default_rng(seed); res = []
for i in range(N):
    p0 = random_start(rng, (70, 3000), informed=False) if i % 2 else random_start(rng, (70, 3000), informed=True)
    t0 = time.time(); q = lsq(r, p0, 150)
    res.append(dict(i=i, chi2=float(2 * q.cost), p=q.x.tolist(), p0=p0.tolist(), informed=bool(i % 2 == 0)))
    json.dump(res, open(out, 'w')); print(i, '%.1f P2=%.1f e2=%.2f m3=%.2f  start P2=%.0f %.0fs' % (res[-1]['chi2'], q.x[6], q.x[8] ** 2 + q.x[9] ** 2, q.x[5], p0[6], time.time() - t0), flush=True)
