"""Fit Carousel's own orbit to DR4's per-pass positions from scratch (P, e free), never starting from DPAC's solution.
Then (b) fit with period fixed at the TESS eclipse-timing value. Writes data/fit.json."""
import sys, json, time, numpy as np
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
sys.path.insert(0, "/home/user/transit-trials/searches/TTS-0181/scripts")
from common import elements
d = dict(np.load(sys.argv[1]))
t_ref = float(np.mean(d['t']))
t0 = time.time()
best = G.fit_orbit(d, n_starts=20, seed=1)
print('free fit', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in best.items()}, round(time.time()-t0), 's')
best['elements'] = dict(zip(('a0_mas', 'incl_deg', 'node_deg', 'omega_deg'), elements(best['A'], best['B'], best['F'], best['G'])))
print(best['elements'])
# (b) period fixed at the timing orbit, e free, period scan around it
res = []
from scipy.optimize import minimize
def chi_fixedP(x, P):
    e = 0.98/(1+np.exp(-x[0])); tp = x[1]*P/(2*np.pi)
    return G.lin_fit(d, P, e, tp, t_ref)[0]
for P in (2127.0, 2127-5, 2127+5, 2127-20, 2127+20):
    bb = None
    for e0 in (-2.0, 0.0):
        for ph0 in np.linspace(0, 2*np.pi, 8, endpoint=False):
            r = minimize(chi_fixedP, [e0, ph0], args=(P,), method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-6, maxiter=800))
            if bb is None or r.fun < bb.fun: bb = r
    e = 0.98/(1+np.exp(-bb.x[0])); chi, beta = G.lin_fit(d, P, e, bb.x[1]*P/(2*np.pi), t_ref)
    res.append(dict(P=P, e=float(e), chi2=float(chi), beta=beta.tolist(), elements=dict(zip(('a0_mas','incl_deg','node_deg','omega_deg'), elements(*beta[5:9])))))
    print('P fixed', P, 'e', round(e, 3), 'chi2', round(chi, 2), res[-1]['elements'])
json.dump(dict(n_pass=int(len(d['t'])), t_ref=t_ref, free=best, fixedP=res), open(sys.argv[2], 'w'), indent=1)
