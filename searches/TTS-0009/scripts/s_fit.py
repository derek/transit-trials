# Free-density transit fit (no stellar prior; circular orbit). batman, exposure-integrated per cadence group,
# phase-binned to 2 min per group, one jitter term per group, emcee. usage: s_fit.py <TIC> <src> [nsteps]
# Generalised from toi-revet/TIC279475441/scripts/fit.py. LD: quadratic from Claret (leo_vetter.quadratic_ldc).
import sys, numpy as np, batman, emcee
from scipy.optimize import minimize
from common import *
from leo_vetter.stellar import quadratic_ldc
tic = int(sys.argv[1]); src = sys.argv[2]; nsteps = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
tg = target(tic); st = load(tic, 'star.json'); P0, T00, D = tg['P'], tg['T0'], tg['dur_h'] / 24
U = [float(x) for x in quadratic_ldc(float(st['inputs']['Teff'].split('+')[0]), float(st['logg'][1]))]
z = detrended(tic, src)
if z is None: save(tic, f'fit_{src}.json', dict(outcome='unmeasured', reason='no light curve')); sys.exit()
t, f, c = z['t'], z['f'], z['cad']; W = max(0.35, 1.6 * D)
x = phase(t, P0, T00); w = np.abs(x) < W; x, f, c = x[w], f[w], c[w]
groups = []
for cad in np.unique(np.round(c * 1440)):
    m = np.round(c * 1440) == cad
    if m.sum() < 100: continue
    cd = cad / 1440; bw = 2 / 1440; b = np.round(x[m] / bw).astype(int); _, iv = np.unique(b, return_inverse=True)
    n = np.bincount(iv); xb = np.bincount(iv, x[m]) / n; fb = np.bincount(iv, f[m]) / n
    sd = np.std(f[m][np.abs(x[m]) > 0.8 * D]); eb = sd / np.sqrt(n)
    pm = batman.TransitParams(); pm.t0 = 0; pm.per = P0; pm.rp = 0.03; pm.a = 10; pm.inc = 89; pm.ecc = 0; pm.w = 90; pm.u = U; pm.limb_dark = 'quadratic'
    M = batman.TransitModel(pm, xb, supersample_factor=max(int(round(cd / 0.0007)), 1), exp_time=cd)
    groups.append(dict(cad=float(cad), x=xb, f=fb, e=eb, M=M, pm=pm, npts=int(m.sum())))
Gc = 6.674e-8
def ar_of(rho): return (Gc * rho * (P0 * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
def lnp(p):
    dt, k, lrho, b, f0 = p[:5]; lj = p[5:]; rho = 10 ** lrho; ar = ar_of(rho)
    if not (0.005 < k < 0.7 and -3 < lrho < 2 and 0 <= b < 1 + k and ar > 1.5 and abs(dt) < 0.05): return -np.inf
    if np.any(lj < -12) or np.any(lj > -3): return -np.inf
    inc = np.degrees(np.arccos(b / ar)); L = 0
    for g, j in zip(groups, lj):
        pm = g['pm']; pm.t0 = dt; pm.rp = k; pm.a = ar; pm.inc = inc
        mo = g['M'].light_curve(pm) * f0; s2 = g['e'] ** 2 + np.exp(2 * j)
        L += -0.5 * np.sum((g['f'] - mo) ** 2 / s2 + np.log(s2))
    return L
ng = len(groups); k0 = np.sqrt(max(tg['depth_ppm'], 100) * 1e-6); best = None
for b0 in [0.2, 0.6, 0.9, 1.0]:
    for lr in [-1.5, -0.8, 0.0, 0.7]:
        r = minimize(lambda p: -lnp(p), np.r_[0, k0, lr, b0, 1.0, [-9] * ng], method='Nelder-Mead', options=dict(maxiter=8000, maxfev=8000, xatol=1e-6, fatol=1e-4))
        if np.isfinite(r.fun) and (best is None or r.fun < best.fun): best = r
nd = len(best.x); nw = max(40, 2 * nd + 2)
rng = np.random.default_rng(1); pos = best.x + 1e-4 * rng.standard_normal((nw, nd)); pos[:, 3] = np.abs(pos[:, 3])
S = emcee.EnsembleSampler(nw, nd, lnp); S.run_mcmc(pos, nsteps, progress=False)
ch = S.get_chain(discard=nsteps // 3, flat=True, thin=5); lp = S.get_log_prob(discard=nsteps // 3, flat=True, thin=5)
np.save(os.path.join(wdir(tic), f'chain_{src}.npy'), ch)
dt, k, lrho, b = ch[:, 0], ch[:, 1], ch[:, 2], ch[:, 3]; rho = 10 ** lrho; ar = ar_of(rho); inc = np.arccos(b / ar)
T14 = P0 / np.pi * np.arcsin(np.sqrt(np.clip((1 + k) ** 2 - b ** 2, 0, None)) / (ar * np.sin(inc))) * 24
q = lambda a: [float(np.percentile(a, 16)), float(np.median(a)), float(np.percentile(a, 84))]
Rs = st['R_sun'][1]
res = dict(src=src, groups=[(g['cad'], g['npts']) for g in groups], t0_btjd=q(T00 + dt), k=q(k), rho_star_cgs=q(rho), b=q(b), a_R=q(ar), T14_h=q(T14),
           Rp_earth=q(k * Rs * 109.1), grazing_frac=float(np.mean(b > 1 - k)), k_p99=float(np.percentile(k, 99)), b_p01=float(np.percentile(b, 1)),
           rho_p01=float(np.percentile(rho, 1)), rho_p99=float(np.percentile(rho, 99)), acc=float(np.mean(S.acceptance_fraction)), maxlnp=float(lp.max()), nsteps=nsteps, ld=U)
try: res['tau'] = [float(v) for v in S.get_autocorr_time(quiet=True)]
except Exception as e: res['tau'] = str(e)
# compare with own star
sr = st['rho_cgs']; srs = (sr[2] - sr[0]) / 2; lr = np.log10(rho)
res['rho_ratio_fit_over_star'] = float(np.median(rho) / sr[1])
res['rho_tension_sigma_log'] = float((np.median(lr) - np.log10(sr[1])) / np.hypot(np.std(lr), 0.434 * srs / sr[1]))
print(json.dumps({a: v for a, v in res.items() if a != 'tau'}))
save(tic, f'fit_{src}.json', res)
