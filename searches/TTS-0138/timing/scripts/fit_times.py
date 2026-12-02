"""Fit every TESS dip of TOI-1434.01 with its own mid-time (a timing fit), one shared dip shape.

Data: NASA SPOC 2-minute light curve (lccache), quality-flagged points dropped, +-0.7 d round each dip. Model: batman,
shared radius ratio k, a/R*, impact b; quadratic limb darkening fixed (u1 0.45, u2 0.20 for a 5,400 K dwarf); circular
orbit at P = 29.871853 d (only used for the shape); each dip its own mid-time and its own straight-line baseline
(solved by least squares at every step). Errors: emcee, with each dip's point errors scaled by its red-noise factor
(beta, from binned residuals of a first fit). Starting times are NASA's schedule, never our earlier scan, so the fit
has to move them itself; a time that ends where it started is reported as such.
Sector 75's dip sits next to a scattered-light stretch: it is fitted, and also left out in a second run.
Run from the repository root. Writes timing/data/times.json."""
import json, sys, numpy as np, batman, emcee
from scipy.optimize import minimize
import transit.data as d

P = 29.871853; T0 = 1703.408327
L = d.load(138588540, 'spoc2min')
t = np.asarray(L['t']); f = np.asarray(L['f']); e = np.asarray(L['e']); q = np.asarray(L['q']); s = np.asarray(L['s'])
ok = np.isfinite(f) & np.isfinite(e) & (q == 0)
EPOCHS = [0, 1, 6, 24, 31, 55]
win = []
for n in EPOCHS:
    tc = T0 + n * P
    m = ok & (np.abs(t - tc) < 0.7)
    win.append(dict(n=n, sector=int(np.median(s[m])), tc0=tc, t=t[m], f=f[m] / np.median(f[m]), e=e[m] / np.median(f[m])))


def model(tt, tc, k, ar, b):
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = tc, P, k, ar
    p.inc = np.degrees(np.arccos(min(b / ar, 1))); p.ecc = 0.; p.w = 90.; p.u = [0.45, 0.20]; p.limb_dark = 'quadratic'
    return batman.TransitModel(p, tt).light_curve(p)


def chi2_dip(w, tc, k, ar, b, beta=1.0):
    m = model(w['t'], tc, k, ar, b)
    A = np.vstack([m, m * (w['t'] - w['tc0'])]).T
    c, *_ = np.linalg.lstsq(A / w['e'][:, None], w['f'] / w['e'], rcond=None)
    r = (w['f'] - A @ c) / (w['e'] * beta)
    return float(r @ r), w['f'] - A @ c


def run(use):
    W = [win[i] for i in use]
    def nll(th, betas):
        k, ar, b = th[:3]; tcs = th[3:]
        if not (0.005 < k < 0.1 and 5 < ar < 200 and 0 <= b < 1 + k) or np.any(np.abs(tcs - [w['tc0'] for w in W]) > 0.4):
            return np.inf
        return 0.5 * sum(chi2_dip(w, tc, k, ar, b, be)[0] for w, tc, be in zip(W, tcs, betas))
    x0 = np.r_[0.026, 50., 0.4, [w['tc0'] for w in W]]
    betas = np.ones(len(W))
    best = None
    for it in range(2):                      # second pass with red-noise factors from the first fit's residuals
        cands = []
        for b0 in (0.1, 0.5, 0.8):           # a few starting shapes; mid-times always start at NASA's schedule
            for ar0 in (30., 60.):
                x = x0.copy(); x[1] = ar0; x[2] = b0
                for sh in np.linspace(-0.25, 0.25, 11) if it == 0 else [0]:
                    pass
                r = minimize(nll, x, args=(betas,), method='Nelder-Mead', options=dict(maxiter=20000, maxfev=20000, xatol=1e-6, fatol=1e-3))
                cands.append(r)
        best = min(cands, key=lambda r: r.fun)
        # per-dip grid in time, others fixed, to escape local minima (the box scan found dips hours away)
        x = best.x.copy()
        for j, w in enumerate(W):
            grid = w['tc0'] + np.linspace(-0.35, 0.35, 281)
            vals = [chi2_dip(w, g, *x[:3], betas[j])[0] for g in grid]
            x[3 + j] = grid[int(np.argmin(vals))]
        best = minimize(nll, x, args=(betas,), method='Nelder-Mead', options=dict(maxiter=40000, maxfev=40000, xatol=1e-7, fatol=1e-4))
        if it == 0:
            newb = []
            for j, w in enumerate(W):
                _, res = chi2_dip(w, best.x[3 + j], *best.x[:3])
                rms1 = np.std(res / w['e'])
                nb = int(len(res) / 15)          # 30-minute bins of 2-minute points
                rb = np.array([res[i * 15:(i + 1) * 15].mean() for i in range(nb)])
                expect = np.std(res) / np.sqrt(15)
                newb.append(max(1.0, rms1) * max(1.0, np.std(rb) / expect))
            betas = np.array(newb)
    nd = len(best.x); nw = 4 * nd
    p0 = best.x + 1e-5 * np.random.default_rng(1).standard_normal((nw, nd)) * np.r_[0.01, 10, 0.1, np.ones(nd - 3) * 0.1]
    lp = lambda th: -nll(th, betas)
    sam = emcee.EnsembleSampler(nw, nd, lp)
    sam.run_mcmc(p0, 4000, progress=False)
    ch = sam.get_chain(discard=1500, flat=True)
    out = dict(sectors=[w['sector'] for w in W], epochs=[w['n'] for w in W], betas=betas.tolist(), chi2_min=2 * best.fun,
               n_points=int(sum(len(w['t']) for w in W)), acceptance=float(np.mean(sam.acceptance_fraction)))
    names = ['k', 'a_over_R', 'b']
    for i, nm in enumerate(names):
        lo, md, hi = np.percentile(ch[:, i], [16, 50, 84]); out[nm] = [lo, md, hi]
    tim = []
    for j, w in enumerate(W):
        lo, md, hi = np.percentile(ch[:, 3 + j], [16, 50, 84])
        tim.append(dict(epoch=w['n'], sector=w['sector'], tc_nasa=w['tc0'], tc=[lo, md, hi], err_min=(hi - lo) / 2 * 1440,
                        offset_from_nasa_min=(md - w['tc0']) * 1440, unmoved=bool(abs(md - w['tc0']) * 1440 < 0.5)))
    out['times'] = tim
    ar = ch[:, 1]; rho = 3 * np.pi * ar ** 3 / (6.674e-8 * (P * 86400) ** 2) / 1.41   # solar units
    out['rho_star_solar'] = list(np.percentile(rho, [16, 50, 84]))
    return out


res = dict(note=__doc__.split('\n')[0], all_six=run(range(6)), without_s75=run(range(5)))
json.dump(res, open('searches/TTS-0138/timing/data/times.json', 'w'), indent=1)
for key in ('all_six', 'without_s75'):
    r = res[key]
    print(key, 'k', [round(x, 4) for x in r['k']], 'a/R', [round(x, 1) for x in r['a_over_R']], 'b', [round(x, 2) for x in r['b']],
          'rho', [round(x, 2) for x in r['rho_star_solar']], 'betas', [round(x, 2) for x in r['betas']], 'acc', round(r['acceptance'], 2))
    for tm in r['times']:
        print('  S%d n=%d offset %+.1f +- %.1f min' % (tm['sector'], tm['epoch'], tm['offset_from_nasa_min'], tm['err_min']))
