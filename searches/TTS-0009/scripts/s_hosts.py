# Profile over host density + companion-host test (generalised from toi-revet/TIC279475441/scripts/hosts.py).
# (1) grid of fixed host densities -> which densities the transit SHAPE allows (dchi2 vs best).
# (2) bound dwarf companion of mass Mc (same distance; dilution from its TESS-band flux share) as the host:
#     dchi2 vs the target-host fit at our own measured density. Excluded: dchi2 > 25, disfavoured > 9 (halve for red noise).
import sys, numpy as np, batman
from scipy.optimize import minimize
from common import *
from leo_vetter.stellar import quadratic_ldc
tic = int(sys.argv[1]); src = sys.argv[2] if len(sys.argv) > 2 else 'qlp'
tg = target(tic); st = load(tic, 'star.json'); P0, T00, D = tg['P'], tg['T0'], tg['dur_h'] / 24; Gc = 6.674e-8
U = [float(x) for x in quadratic_ldc(float(st['inputs']['Teff'].split('+')[0]), float(st['logg'][1]))]
z = detrended(tic, src); t, f, c = z['t'], z['f'], z['cad']; W = max(0.35, 1.6 * D)
x = phase(t, P0, T00); w = np.abs(x) < W; x, f, c = x[w], f[w], c[w]; groups = []
for cad in np.unique(np.round(c * 1440)):
    m = np.round(c * 1440) == cad
    if m.sum() < 100: continue
    cd = cad / 1440; b = np.round(x[m] / (2 / 1440)).astype(int); _, iv = np.unique(b, return_inverse=True)
    n = np.bincount(iv); xb = np.bincount(iv, x[m]) / n; fb = np.bincount(iv, f[m]) / n; sd = np.std(f[m][np.abs(x[m]) > 0.8 * D]); eb = sd / np.sqrt(n)
    pm = batman.TransitParams(); pm.t0 = 0; pm.per = P0; pm.rp = 0.03; pm.a = 10; pm.inc = 89; pm.ecc = 0; pm.w = 90; pm.u = U; pm.limb_dark = 'quadratic'
    groups.append(dict(x=xb, f=fb, e=eb, M=batman.TransitModel(pm, xb, supersample_factor=max(int(round(cd / 0.0007)), 1), exp_time=cd), pm=pm))
ng = len(groups)
def nll(p, rho, dil):
    dt, k, b, f0 = p[:4]; lj = p[4:]; ar = (Gc * rho * (P0 * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
    if not (0.003 < k < 0.95 and 0 <= b < 1 + k and abs(dt) < 0.05 and ar > 1.2) or np.any(lj < -12) or np.any(lj > -3): return 1e30
    inc = np.degrees(np.arccos(min(b / ar, 1))); L = 0
    for g, j in zip(groups, lj):
        pm = g['pm']; pm.t0 = dt; pm.rp = k; pm.a = ar; pm.inc = inc
        mo = (1 - (1 - g['M'].light_curve(pm)) * dil) * f0; s2 = g['e'] ** 2 + np.exp(2 * j); L += 0.5 * np.sum((g['f'] - mo) ** 2 / s2 + np.log(s2))
    return L
k00 = np.sqrt(max(tg['depth_ppm'], 100) * 1e-6)
def best(rho, dil=1.0):
    rs = []
    for k0 in [k00 / np.sqrt(dil), 2 * k00 / np.sqrt(dil), 0.4]:
        for b0 in [0.3, 0.8, 0.95, 1.05]:
            if k0 > 0.94 or b0 >= 1 + k0: continue
            rs.append(minimize(nll, np.r_[0.0, k0, b0, 1.0, [-9] * ng], args=(rho, dil), method='Nelder-Mead', options=dict(maxiter=5000, maxfev=5000, xatol=1e-6, fatol=1e-4)))
    r = min(rs, key=lambda r: r.fun); return float(r.fun), r.x
out = dict(src=src, profile=[], companions=[])
for lr in np.arange(-2.0, 1.21, 0.2):
    v, xx = best(10 ** lr); out['profile'].append(dict(log_rho=float(lr), nll=v, k=float(xx[1]), b=float(xx[2])))
mn = min(p['nll'] for p in out['profile'])
for p in out['profile']: p['dchi2'] = 2 * (p['nll'] - mn)
ok = [p['log_rho'] for p in out['profile'] if p['dchi2'] < 9]; out['allowed_rho_range_dchi2_lt9'] = [10 ** min(ok), 10 ** max(ok)]
rho_t = st['rho_cgs'][1]; ref, xr = best(rho_t); out['target'] = dict(rho=rho_t, nll=ref, k=float(xr[1]), b=float(xr[2]), dchi2_vs_profile_min=2 * (ref - mn))
seq = [(1.2, 1.20, 3.6, 0.55), (1.0, 1.00, 4.7, 0.75), (0.9, 0.90, 5.3, 0.85), (0.8, 0.78, 5.9, 1.0), (0.7, 0.68, 6.6, 1.2), (0.6, 0.58, 7.5, 1.6), (0.5, 0.48, 8.6, 2.0),
       (0.4, 0.39, 9.6, 2.4), (0.3, 0.30, 10.6, 2.7), (0.2, 0.21, 11.9, 3.0), (0.1, 0.12, 14.5, 3.6)]
MGp = st['M_G'][1]; BRp = st['bp_rp'] - 0.4 * (2.6 * 0.05)
for Mc, Rc, MG, BR in seq:
    if Mc > st['M_sun'][1]: continue
    dT = (MG - MGp) - 0.45 * (BR - BRp); fr = 10 ** (-0.4 * dT); dil = fr / (1 + fr); rho = 1.41 * Mc / Rc ** 3
    v, xx = best(rho, dil)
    out['companions'].append(dict(Mc=Mc, Rc=Rc, rho=rho, flux_ratio=fr, dil=dil, k=float(xx[1]), b=float(xx[2]), R_body_Rearth=float(xx[1] * Rc * 109.1), dchi2=2 * (v - ref)))
    print(tic, 'Mc %.1f rho %.2f F_c/F_t %.4f k %.3f b %.2f R_body %.1f Re dchi2 %+.1f' % (Mc, rho, fr, xx[1], xx[2], xx[1] * Rc * 109.1, 2 * (v - ref)), flush=True)
out['excluded_Mc_dchi2_gt25'] = [c['Mc'] for c in out['companions'] if c['dchi2'] > 25]
out['disfavoured_Mc_dchi2_gt9'] = [c['Mc'] for c in out['companions'] if c['dchi2'] > 9]
print(tic, 'allowed rho', out['allowed_rho_range_dchi2_lt9'], 'target', out['target'])
save(tic, f'hosts_{src}.json', out)
