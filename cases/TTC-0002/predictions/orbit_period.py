"""Run from the repository root: python3 cases/TTC-0002/predictions/orbit_period.py > cases/TTC-0002/predictions/orbit_period.json

Metronome (TIC 55369219): light-travel-time orbit fitted to the sector-binned eclipse timings, period error
from the fit covariance (scaled by the reduced chi2) and from a bootstrap over sectors."""
import csv, json, sys
import numpy as np
from scipy.optimize import least_squares
SRC = "searches/TTS-0002/stellar-retest-2026-11-26/data/etv_sector_binned_TIC55369219.csv"
r = list(csv.DictReader(open(SRC)))
T = np.array([float(x['T']) for x in r]); oc = np.array([float(x['oc']) for x in r]); e = np.array([float(x['e']) for x in r])
def kep(M, ec):
    E = M.copy()
    for _ in range(50): E = E-(E-ec*np.sin(E)-M)/(1-ec*np.cos(E))
    return E
def model(p, t):
    c0, c1, A, P, tp, sq_c, sq_s = p
    ec = sq_c**2+sq_s**2; w = np.arctan2(sq_s, sq_c)
    E = kep(2*np.pi*(t-tp)/P % (2*np.pi), ec); nu = 2*np.arctan2(np.sqrt(1+ec)*np.sin(E/2), np.sqrt(1-ec)*np.cos(E/2))
    return c0+c1*(t-2500)/1000+A*((1-ec**2)/(1+ec*np.cos(nu))*np.sin(nu+w)+ec*np.sin(w))
def fit(t, y, s, p0):
    return least_squares(lambda p: (model(p, t)-y)/s, p0, x_scale='jac')
best = None
for P in np.linspace(560, 700, 15):
    for tp in np.linspace(0, P, 8, endpoint=False):
        for w in (0, 1.5, 3, 4.5):
            f = fit(T, oc, e, [0, 0, 5, P, 1400+tp, 0.5*np.cos(w), 0.5*np.sin(w)])
            if best is None or f.cost < best.cost: best = f
J = best.jac; cov = np.linalg.inv(J.T@J); chi2r = 2*best.cost/(len(T)-len(best.x)); cov *= max(1, chi2r)
rng = np.random.default_rng(1); boots = []
for _ in range(300):
    i = rng.integers(0, len(T), len(T))
    if len(set(i)) < 10: continue
    boots.append(fit(T[i], oc[i], e[i], best.x).x[3])
out = {'made_by': 'cases/TTC-0002/predictions/orbit_period.py', 'source': SRC, 'n_sectors': len(T), 'period_d': best.x[3], 'period_err_cov_d': float(np.sqrt(cov[3, 3])), 'reduced_chi2': chi2r,
       'period_bootstrap_16_50_84': np.percentile(boots, [16, 50, 84]).tolist(),
       'period_bootstrap_2.5_97.5': np.percentile(boots, [2.5, 97.5]).tolist(),
       'amplitude_min': best.x[2], 'e': float(best.x[5]**2+best.x[6]**2)}
print(json.dumps(out, indent=1, default=float))
