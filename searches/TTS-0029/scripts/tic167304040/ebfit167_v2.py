"""Eclipse-shape vs star-size consistency for the two new EBs (new in re-test).
Simple detached-EB model: two limb-darkened spheres (quadratic LD, TESS-band values for ~5800-6100 K), Keplerian orbit,
free: sum of fractional radii (R1+R2)/a, radius ratio k, cos i, surface-brightness ratio J, third light L3, small T0 shift,
(e cos w, e sin w for the eccentric star). Each eclipse is normalised by a line fitted to its own flanks (removes spots).
Output: (R1+R2)/a -> with Kepler's law and masses from Gaia/2MASS photometry -> R1, R2 in solar radii, compared with
the radius the Gaia distance + brightness + colour imply."""
import sys, numpy as np, pandas as pd, json
from scipy.optimize import least_squares
tic = 167304040
C = dict(P=5.819133, T0=1549.199829, sec=0.432592, ecc=True, win=0.20)
P = C['P']
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
_d=lc.lightcurve(tic,'spoc2min'); _g=_d.good(); t=np.asarray(_g['time'],float); f=np.asarray(_g['pdcsap_flux'],float); _s=np.asarray(_g['sector'],int)
_ok=np.isfinite(t)&np.isfinite(f)&(f>0); t,f,_s=t[_ok],f[_ok],_s[_ok]
_B=pd.read_csv('/home/user/transit-trial/searches/TTS-0002/stellar-retest-2026-11-26/data/etv_sector_binned_TIC167304040.csv')
for _sec in np.unique(_s):
    _m=_s==_sec; f[_m]/=np.median(f[_m]); _r=_B[_B.sec==_sec]
    t[_m]=t[_m]-(float(_r.oc.iloc[0])/1440. if len(_r) else 0.0)   # remove the timing drift so eclipses stack
_k=np.arange(len(t))%3==0; t,f=t[_k],f[_k]   # every 3rd point: speed
gd = np.isfinite(f) & (f > 0.6) & (f < 1.3); t, f = t[gd], f[gd]   # drop gross outliers (e.g. 140x spikes in the single-pixel series)
u1, u2 = 0.30, 0.25   # TESS band, ~6400 K
NR = 120
def blocked(dist, rf, rb):
    """fraction of back star's (radius rb) light blocked by front disk rf at centre distance dist (arrays)"""
    rho = (np.arange(NR) + 0.5) / NR * rb; drho = rb / NR
    mu = np.sqrt(1 - (rho / rb) ** 2); I = 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2
    tot = np.sum(I * 2 * np.pi * rho * drho)
    D = dist[:, None]; R = rho[None, :]
    with np.errstate(invalid='ignore', divide='ignore'):
        cosv = (R ** 2 + D ** 2 - rf ** 2) / (2 * R * D)
        frac = np.where(D + R <= rf, 1.0, np.where((R >= D + rf) | (D >= R + rf), 0.0, np.arccos(np.clip(cosv, -1, 1)) / np.pi))
    return np.sum(frac * I * 2 * np.pi * R * drho, axis=1) / tot
def kep(M, e):
    E = M.copy()
    for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E
def model(p, tt):
    dt0, rs, k, ci, J, L3 = p[:6]
    ec, es = (p[6], p[7]) if C['ecc'] else (0.0, 0.0)
    e = np.hypot(ec, es); w = np.arctan2(es, ec)
    r1 = rs / (1 + k); r2 = rs * k / (1 + k)
    # time of periastron from primary-eclipse condition (true anomaly = pi/2 - w)
    nu0 = np.pi / 2 - w; E0 = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu0 / 2)); M0 = E0 - e * np.sin(E0)
    M = 2 * np.pi * (tt - C['T0'] - dt0) / P + M0
    E = kep(np.mod(M, 2 * np.pi), e); nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = (1 - e ** 2) / (1 + e * np.cos(nu))
    X = -r * np.cos(nu + w); Y = -r * np.sin(nu + w) * ci; Z = r * np.sin(nu + w)   # Z>0: star 2 in front (primary eclipse)
    sep = np.hypot(X, Y)
    L1 = 1.0; L2 = J * k ** 2
    fl = np.where(Z > 0, L1 * (1 - blocked(sep, r2, r1)) + L2, L1 + L2 * (1 - blocked(sep, r1, r2)))
    return (fl + L3 * (L1 + L2)) / ((1 + L3) * (L1 + L2))
# select and locally normalise each eclipse
sel = []; ff = np.full_like(f, np.nan)
for ph in (0.0, C['sec']):
    for k_ in np.unique(np.round((t - C['T0'] - ph * P) / P)):
        tc = C['T0'] + (k_ + ph) * P; w_ = np.abs(t - tc) < C['win'] * 1.8
        fl_ = np.abs(t - tc) > C['win']
        if (w_ & fl_).sum() < 10 or (w_ & ~fl_).sum() < 5: continue
        cf = np.polyfit(t[w_ & fl_] - tc, f[w_ & fl_], 1); ff[w_] = f[w_] / np.polyval(cf, t[w_] - tc); sel.append(w_)
m = np.any(sel, axis=0) & np.isfinite(ff)
tt, yy = t[m], ff[m]
for _ in range(3):   # clip >5 sigma points relative to a running median in phase
    o = np.argsort(((tt - C['T0']) / P) % 1); from scipy.ndimage import median_filter as _mf
    r = yy[o] - _mf(yy[o], 31, mode='nearest'); s_ = 1.4826 * np.median(np.abs(r)); keep = np.ones(len(yy), bool); keep[o[np.abs(r) > 5 * s_]] = False
    tt, yy = tt[keep], yy[keep]
sig = 1.4826 * np.median(np.abs(np.diff(yy))) / np.sqrt(2)
p0 = [0, 0.13, 1.0, 0.08, 0.9, 0.1] + ([-0.106, 0.061] if C['ecc'] else [])
lo = [-0.06, 0.02, 0.3, 0.0, 0.05, 0.0] + ([-0.4, -0.4] if C['ecc'] else [])
hi = [0.06, 0.6, 3.0, 0.5, 3.0, 20.0] + ([0.4, 0.4] if C['ecc'] else [])
best = None
for rs0 in (0.1, 0.15, 0.25):
    for ci0 in (0.02, 0.08, 0.15):
        for L30 in (0.0, 1.0, 3.0):
            p = list(p0); p[1] = rs0; p[3] = ci0; p[5] = L30
            r = least_squares(lambda q: (model(q, tt) - yy) / sig, p, bounds=(lo, hi), max_nfev=400)
            if best is None or r.cost < best.cost: best = r
p = best.x; chi2r = 2 * best.cost / (len(yy) - len(p))
J_ = best.jac; cov = np.linalg.pinv(J_.T @ J_) * max(chi2r, 1)
err = np.sqrt(np.diag(cov))
names = ['dT0', 'r1_plus_r2', 'k', 'cos_i', 'J', 'L3'] + (['ecosw', 'esinw'] if C['ecc'] else [])
res = {n: (float(v), float(e)) for n, v, e in zip(names, p, err)}
res['chi2r'] = chi2r; res['n'] = int(len(yy))

import os
if os.environ.get('L3ZERO'):
    lo2=list(lo); hi2=list(hi); lo2[5]=0; hi2[5]=1e-9; q0=list(p); q0[5]=0
    best0=None
    for rs0 in (0.18,0.22,0.26):
        for ci0 in (0.03,0.07,0.12):
            q=list(q0); q[1]=rs0; q[3]=ci0
            r=least_squares(lambda qq: (model(qq, tt) - yy) / sig, q, bounds=(lo2, hi2), max_nfev=400)
            if best0 is None or r.cost<best0.cost: best0=r
    res['L3_zero']=dict(params=[float(v) for v in best0.x],dchi2_vs_free=float(2*(best0.cost-best.cost)/max(chi2r,1)))
print(json.dumps(res, indent=1))
json.dump(res, open(f'ebfit_{tic}_v2.json', 'w'), indent=1)
