"""Multi-orbit along-scan fits (extends ops/gaia-dr4/scripts/bh_gb5.py to several orbits at once). Everything else linear."""
import sys, numpy as np
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
from scipy.optimize import minimize
TWO = 2 * np.pi
EMAX = 0.999
def design(d, orbits, t_ref):
    """orbits: list of (P, e, tp). Columns: 5 astrometric + (A,B,F,G) per orbit."""
    cols = [G.design(d, None, t_ref=t_ref)]
    for P, e, tp in orbits:
        cols.append(G.design(d, P, e, tp, t_ref)[:, 5:])
    return np.hstack(cols)
def lin(d, orbits, t_ref, extra=None):
    M = design(d, orbits, t_ref)
    if extra is not None: M = np.hstack([M, extra])
    w = 1 / d['sig']; Mw = M * w[:, None]; yw = d['w'] * w
    b, *_ = np.linalg.lstsq(Mw, yw, rcond=None); r = yw - Mw @ b
    return float(r @ r), b
def unpack(x):
    out = []
    for i in range(0, len(x), 3):
        P = np.exp(x[i]); e = EMAX / (1 + np.exp(-x[i+1])); out.append((P, e, x[i+2] * P / TWO))
    return out
def chi_nl(x, d, t_ref, fixed=()):
    orbs = unpack(x) + list(fixed)
    return lin(d, orbs, t_ref)[0]
def fit_fixedP(d, P, t_ref, fixed=(), n_e=(-3., -1., 0., 1.5, 3., 5., 7.), n_ph=120):
    """One orbit at fixed period P (e, phase free) + optional extra fixed orbits. Returns (chi2, e, tp, beta)."""
    best = None
    def f(y):
        e = EMAX / (1 + np.exp(-y[0])); tp = y[1] * P / TWO
        return lin(d, [(P, e, tp)] + list(fixed), t_ref)[0]
    starts = [(e0, ph) for e0 in n_e for ph in np.linspace(0, TWO, n_ph, endpoint=False)]
    vals = sorted((f(s), s) for s in starts)[:6]
    for v, s in vals:
        r = minimize(f, s, method='Nelder-Mead', options=dict(xatol=1e-5, fatol=1e-5, maxiter=600))
        if best is None or r.fun < best.fun: best = r
    e = 0.98 / (1 + np.exp(-best.x[0])); tp = best.x[1] * P / TWO
    chi, beta = lin(d, [(P, e, tp)] + list(fixed), t_ref)
    return float(chi), float(e), float(tp), beta
def elements(A, B, F, G_):
    u = (A*A+B*B+F*F+G_*G_)/2; v = A*G_-B*F
    a0 = np.sqrt(u+np.sqrt(max(u*u-v*v, 0)))
    om_p = np.arctan2(B-F, A+G_); om_m = np.arctan2(B+F, G_-A)
    return float(a0), float(np.degrees(np.arccos(np.clip(v/(a0*a0), -1, 1)))), float(np.degrees((om_p-om_m)/2) % 360), float(np.degrees((om_p+om_m)/2) % 360)
