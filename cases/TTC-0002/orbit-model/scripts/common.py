"""Shared set-up for Metronome's three-star model (TIC 55369219, HD 34001).
The gravity + eclipse model itself is Carousel's (cases/TTC-0006/orbit-model/scripts/photodyn.py, ecl.py), imported
unchanged: N-body integration of the three stars, the pair's state at each eclipse, Kepler motion inside the
eclipse window, light-travel time, limb-darkened discs.
Environment: T3_WORK = scratch folder with windows*.npz (prep.py); T3_WIN = which windows file (default windows.npz)."""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'TTC-0006', 'orbit-model', 'scripts'))
WORK = os.environ.get('T3_WORK', 'work')
import numpy as np, photodyn as PD
from scipy.optimize import least_squares
DATA = os.path.join(HERE, '..', 'data'); BEST = os.environ.get('T3_BEST', os.path.join(DATA, 'best_fit.json'))
N = PD.NAMES
U = tuple(float(x) for x in os.environ.get('T3_LD', '0.25,0.30').split(','))   # quadratic limb darkening, TESS band, Teff ~6650 K, log g ~4 (Claret 2017, rounded); T3_LD overrides
m = PD.Model(win=os.path.join(WORK, os.environ.get('T3_WIN', 'windows.npz')), u=U)
FULL = (m.t.copy(), m.f.copy(), m.e.copy(), m.w.copy())

# ---- priors --------------------------------------------------------------------------------------------------
# Gaia DR3 double-lined orbit of the pair (nss_two_body_orbit, SB2): P 3.95897 d, e 0.020, K 97.43 +- 0.79 and
# 83.16 +- 0.77 km/s.  (m1+m2) sin^3 i = 1.0361e-7 (1-e^2)^1.5 (K1+K2)^3 P = 2.416 Msun; lighter/heavier = 83.16/97.43.
# Errors doubled from Gaia's because Gaia fitted a constant centre-of-mass velocity while the third star swings it.
SB2 = dict(msini3=2.416, e_msini3=0.088, q=0.8535, e_q=0.023)
H, CK, KB = 6.62607e-34, 2.99792e8, 1.380649e-23
def planck(T, lam=800e-9): return 1/np.expm1(H*CK/(lam*KB*T))
T1 = 6650.0     # Gaia GSP-Phot 6598 K for the blend; the two eclipses are almost equally deep, so the pair are near twins
def ms_R(m3): return 1.0*m3**0.9
def ms_T(m3): return 5772*m3**0.55
def l3_model(d):
    """third-light fraction in TESS if the third star is an ordinary main-sequence star of mass m3"""
    b2 = d['fr']*d['R1']**2/d['R2']**2*planck(T1)           # surface brightness of star 2 from the light ratio
    pair = d['R1']**2*planck(T1)+d['R2']**2*b2
    s3 = ms_R(d['m3'])**2*planck(ms_T(d['m3']))
    return s3/(s3+pair)
def prior(p, sL=0.35, sb2=1.0, light=True):
    d = dict(zip(N, p)); si3 = np.sin(np.radians(d['i1']))**3
    r = [((d['m1']+d['m2'])*si3-SB2['msini3'])/(SB2['e_msini3']*sb2),
         (min(d['m1'], d['m2'])/max(d['m1'], d['m2'])-SB2['q'])/(SB2['e_q']*sb2)]
    if light:
        l3m = l3_model(d)
        r.append((np.log(max(d['l3'], 1e-4)/(1-d['l3']))-np.log(l3m/(1-l3m)))/sL)
    return np.array(r)
# Main fit: Gaia double-lined-orbit prior only. The main-sequence brightness prior (light=True) disagrees with the
# eclipse shapes by ~6 sigma (fit_l3.py), so it is kept as a sensitivity test, not used for the headline numbers.
pr = lambda q: prior(q, light=False)

# ---- fitting -------------------------------------------------------------------------------------------------
SC = dict(m1=0.1, m2=0.1, m3=0.3, P1=1e-6, Tc1=1e-4, h1=0.01, k1=0.01, i1=0.3, P2=20, Tp2=20, h2=0.1, k2=0.1, i2=10, O2=10, R1=0.1, R2=0.1, fr=0.1, l3=0.05)
LO = dict(m1=0.6, m2=0.6, m3=0.02, P1=3.9589, Tc1=2678.0, h1=-0.4, k1=-0.4, i1=70, P2=300, Tp2=-1e5, h2=-0.9, k2=-0.9, i2=0.5, O2=-360, R1=0.6, R2=0.6, fr=0.2, l3=0.0)
HI = dict(m1=2.5, m2=2.5, m3=4.0, P1=3.9593, Tc1=2679.0, h1=0.4, k1=0.4, i1=89.99, P2=2500, Tp2=1e5, h2=0.9, k2=0.9, i2=179.5, O2=360, R1=4.0, R2=4.0, fr=3.0, l3=0.9)
def fit(p0, free, prior=pr, max_nfev=300, verbose=0):
    p0 = dict(p0); idx = [N.index(f) for f in free]
    sc = np.array([SC[f] for f in free]); base = np.array([p0[n] for n in N], float)
    lo = (np.array([LO[f] for f in free])-base[idx])/sc; hi = (np.array([HI[f] for f in free])-base[idx])/sc
    lo = np.minimum(lo, -1e-9); hi = np.maximum(hi, 1e-9)
    npr = len(prior(base)) if prior else 0
    def fu(u):
        p = base.copy(); p[idx] = base[idx]+u*sc
        try: r = m.resid(p)
        except Exception: return np.full(len(m.t)+npr, 1e3)
        if prior: r = np.concatenate([r, prior(p)])
        r[~np.isfinite(r)] = 1e3
        return r
    r = least_squares(fu, np.zeros(len(idx)), bounds=(lo, hi), diff_step=1e-3, max_nfev=max_nfev, ftol=1e-9, xtol=1e-10, verbose=verbose)
    p = base.copy(); p[idx] = base[idx]+r.x*sc
    return dict(zip(N, p.tolist())), r
def refine(p, free=None, prior=pr, rounds=8, tol=0.5, max_nfev=150):
    """repeat fit() until chi2 stops improving by more than tol (least_squares often stops early here)"""
    free = list(N) if free is None else free; last = None
    for it in range(rounds):
        p, r = fit(p, free, prior=prior, max_nfev=max_nfev); c = 2*r.cost
        if last is not None and last-c < tol: break
        last = c
    return p, r
def chi2(p, mask=None):
    r = m.resid([p[n] for n in N]); return float(np.sum((r if mask is None else r[mask])**2))
def chi2_prior(p): return float(np.sum(pr([p[n] for n in N])**2))
def mutual(p):
    rad = np.radians
    return float(np.degrees(np.arccos(np.cos(rad(p['i1']))*np.cos(rad(p['i2']))+np.sin(rad(p['i1']))*np.sin(rad(p['i2']))*np.cos(rad(p['O2'])))))
def e_w(p, j):
    return float(p['h'+j]**2+p['k'+j]**2), float(np.degrees(np.arctan2(p['h'+j], p['k'+j])) % 360)
def random_outer(p, rng, plo=450, phi=900):
    p = dict(p); e2 = rng.uniform(0, 0.6); w2 = rng.uniform(0, 2*np.pi); p['P2'] = rng.uniform(plo, phi)
    p['Tp2'] = 2680+rng.uniform(-0.5, 0.5)*p['P2']; p['h2'] = np.sqrt(e2)*np.sin(w2); p['k2'] = np.sqrt(e2)*np.cos(w2)
    p['i2'] = float(np.degrees(np.arccos(rng.uniform(-0.98, 0.98)))); p['O2'] = rng.uniform(-180, 180); p['m3'] = rng.uniform(0.2, 2.0)
    return p
