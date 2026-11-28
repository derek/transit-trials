"""Shared set-up for the 28 Nov 2026 extra tests (holdout_scratch.py, sens_moved.py, wide_period.py).
T3_WORK = scratch folder holding windows.npz (see ../README.md); T3_BEST = best-fit json (default ../data/best_fit.json)."""
import os, sys, json, time
SCR = os.environ.get('T3_SCRIPTS', os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, SCR)
WORK = os.environ.get('T3_WORK', 'work')
BEST = os.environ.get('T3_BEST', os.path.join(SCR, '..', 'data', 'best_fit.json'))
import numpy as np, photodyn as PD, fitlc as F, priors as PR
m = F.m; N = PD.NAMES; m.u = (0.47, 0.19)
FULL = (m.t.copy(), m.f.copy(), m.e.copy(), m.w.copy())
pr = lambda q: PR.prior(q, N)
def chi2(p, mask=None):
    r = m.resid([p[n] for n in N]); return float(np.sum((r if mask is None else r[mask])**2))
def mutual(p):
    rad = np.radians
    return float(np.degrees(np.arccos(np.cos(rad(p['i1']))*np.cos(rad(p['i2']))+np.sin(rad(p['i1']))*np.sin(rad(p['i2']))*np.cos(rad(p['O2'])))))
def random_outer(p, rng, plo=1500, phi=3200):
    p = dict(p); e2 = rng.uniform(0, 0.6); w2 = rng.uniform(0, 2*np.pi); p['P2'] = rng.uniform(plo, phi)
    p['Tp2'] = 2680+rng.uniform(-0.5, 0.5)*p['P2']; p['h2'] = np.sqrt(e2)*np.sin(w2); p['k2'] = np.sqrt(e2)*np.cos(w2)
    p['i2'] = float(np.degrees(np.arccos(rng.uniform(-0.98, 0.98)))); p['O2'] = rng.uniform(-180, 180); p['m3'] = rng.uniform(0.2, 2.0)
    return p
