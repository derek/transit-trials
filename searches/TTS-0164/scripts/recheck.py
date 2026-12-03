"""Ember (TIC 38699429, TTC-0007): does the result depend on how the light curve was cleaned?

Same NASA TESS-SPOC full-frame light curves (PDCSAP flux, QUALITY == 0), four ways of cleaning them:
  asis    NASA's PDCSAP flux as delivered, only divided by each sector's median (no smoothing at all)
  local   asis, then each transit divided by a straight line fitted to the data 1.7-7 hours either side of it
  gp      a Gaussian-process (celerite Matern-3/2) model of the star's slow changes, fitted per sector with the
          transit times left out, then divided out
  diplo   DIPLO 0.5.0's own cleaning (transit.periodic.prep: 15-minute bins, running median, transit masked),
          i.e. what the toolkit's fit and TRICERATOPS saw
plus, for the blind search only, `median1d`: wotan running median, 1-day window, no transit mask.

Steps: (1) blind box search (BLS, 1-40 d) on asis and median1d, and on the same light curves flipped upside
down as a noise reference; (2) MCMC transit fit (batman, exposure-integrated, same model as paper/scripts/tfit.py)
on local, gp and diplo; (3) odd/even depth comparison on each; (4) per-season depths on gp.
Writes results.json. Usage: python3 recheck.py [nsteps]
"""
import json, sys, time, os
import numpy as np
import batman, emcee, celerite
from celerite import terms
from scipy.optimize import minimize
from astropy.timeseries import BoxLeastSquares
from wotan import flatten
import lccache as lc
from transit import data as tdata, periodic

TIC = 38699429
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')   # outputs go to ../data
NSTEP = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
# reference ephemeris (paper/data/tfit.json), used only to mask transits for cleaning and to cut fit windows
P0, T00, DUR0 = 11.718161193111637, 1329.5278406189477, 1.43 / 24
rng = np.random.default_rng(38699429)
res = dict(tic=TIC, started_utc=time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()))

# ---------- data ----------
d = lc.lightcurve(TIC, 'tess-spoc')
res['lightcurve'] = dict(source='TESS-SPOC full-frame light curves (MAST HLSP), PDCSAP_FLUX, QUALITY == 0, via lccache',
                         fetched_utc=d.meta.get('fetched_utc'), sectors=[int(s) for s in d.meta['sectors_ok']],
                         sectors_without_tess_spoc=[int(s) for s in d.meta['sectors_none']])
L = tdata.from_bundle(d)
g = tdata.good(L)
t, f, e, s = L['t'][g], L['f'][g], L['e'][g], L['s'][g].astype(int)
per = d.meta['per_sector']
texp = np.array([float(per[int(x)]['TIMEDEL']) for x in s])       # exposure from each sector's own header
res['lightcurve']['n_points'] = int(len(t))
res['lightcurve']['exposure_minutes'] = {str(k): round(float(per[k]['TIMEDEL']) * 1440, 2) for k in per}


def phase(tt, P=P0, t0=T00):
    return (((tt - t0) / P + 0.5) % 1 - 0.5) * P


intr = np.abs(phase(t)) < 0.75 * DUR0          # in or right next to a transit (used for masking only)

# ---------- cleaning ----------
def clean_local(t, f, half=0.3, gap=0.07):
    """Each transit divided by a line fitted to out-of-transit points within +-half days. Points outside any
    window are dropped. Epochs with fewer than 6 points on either side are dropped."""
    ep = np.round((t - T00) / P0).astype(int)
    ph = t - (T00 + ep * P0)
    keep = np.zeros(len(t), bool); out = np.full(len(t), np.nan)
    for k in np.unique(ep[np.abs(ph) < half]):
        m = (ep == k) & (np.abs(ph) < half)
        o = m & (np.abs(ph) > gap)
        if (o & (ph < 0)).sum() < 6 or (o & (ph > 0)).sum() < 6:
            continue
        c = np.polyfit(ph[o], f[o], 1)
        out[m] = f[m] / np.polyval(c, ph[m]); keep |= m
    return keep, out


def clean_gp(t, f, s, mask):
    """Per sector: celerite Matern-3/2 GP (+ white noise) fitted to 30-min bins of out-of-transit data,
    prediction at every point divided out."""
    out = np.full(len(t), np.nan); info = {}
    for S in np.unique(s):
        m = s == S
        tt, ff = t[m & ~mask], f[m & ~mask]
        b = np.floor((tt - tt[0]) / (30 / 1440)).astype(int)
        u, inv, c = np.unique(b, return_inverse=True, return_counts=True)
        tb = np.bincount(inv, tt) / c; fb = np.bincount(inv, ff) / c
        ok = c >= max(1, int(np.median(c)) // 2)
        tb, fb = tb[ok], fb[ok]
        # clip flares / glitches from the hyper-parameter fit only
        r = fb - np.median(fb); sd = 1.4826 * np.median(np.abs(r)); keep = np.abs(r) < 5 * sd
        tb, fb = tb[keep], fb[keep]
        y = fb - 1.0
        k = terms.Matern32Term(log_sigma=np.log(np.std(y) + 1e-6), log_rho=np.log(1.0)) + terms.JitterTerm(log_sigma=np.log(sd + 1e-6))
        gp = celerite.GP(k); gp.compute(tb)
        bounds = gp.get_parameter_bounds()
        # the trend may not be shorter than ~0.5 d (4.6 x the transit), so it cannot bend into a 1.4-hour dip
        names = gp.get_parameter_names(); bounds = list(bounds)
        bounds[names.index('kernel:terms[0]:log_rho')] = (np.log(0.5), np.log(30.0))

        def nll(p):
            gp.set_parameter_vector(p)
            v = gp.log_likelihood(y)
            return -v if np.isfinite(v) else 1e25
        p0 = gp.get_parameter_vector()
        r_ = minimize(nll, p0, method='L-BFGS-B', bounds=bounds)
        gp.set_parameter_vector(r_.x)
        mu = gp.predict(y, t[m], return_cov=False)
        out[m] = f[m] / (1.0 + mu)
        info[int(S)] = dict(rho_days=float(np.exp(gp.get_parameter('kernel:terms[0]:log_rho'))),
                            sigma=float(np.exp(gp.get_parameter('kernel:terms[0]:log_sigma'))))
    return out, info


print('cleaning ...', flush=True)
lk, f_local = clean_local(t, f)
f_gp, gpinfo = clean_gp(t, f, s, intr)
res['gp_hyperparameters_by_sector'] = gpinfo
f_med1, _ = flatten(t, f, method='median', window_length=1.0, break_tolerance=0.5, return_trend=True)

# DIPLO 0.5.0's own cleaning, the way its vetting step runs it (transit masked); 15-min bins
st = tdata.star(TIC, gaia=False)
tb_d, fb_d, sd_d, info_d = periodic.prep(L, star=st, mask=(P0, T00, DUR0))
res['diplo_cleaning'] = dict(version=__import__('transit').__version__, window_days=info_d['win'], method=info_d['cleaning'],
                             bin_minutes=info_d['bin_min'], rotation_removed=bool(info_d['rotation']))
# 15-min bins mix exposures only within a sector; bins inherit the exposure of their sector
s_d = np.array([s[np.argmin(np.abs(t - x))] for x in tb_d])
texp_d = np.maximum(np.array([float(per[int(x)]['TIMEDEL']) for x in s_d]), 15 / 1440)

# ---------- (1) blind search ----------
def bls(tt, ff, label):
    b = np.floor((tt - tt[0]) / (30 / 1440)).astype(int)       # 30-min bins, same for every input
    u, inv, c = np.unique(b, return_inverse=True, return_counts=True)
    tb = np.bincount(inv, tt) / c; fb = np.bincount(inv, ff) / c
    ok = np.isfinite(fb)
    tb, fb = tb[ok], fb[ok]
    r = fb - np.median(fb); sd = 1.4826 * np.median(np.abs(r))
    keep = fb < 1 + 4 * sd                                    # clip flares up only; same rule for flipped data
    tb, fb = tb[keep], fb[keep]
    model = BoxLeastSquares(tb, fb)
    durs = np.array([0.03, 0.045, 0.06, 0.08, 0.1, 0.13])
    base = tb.max() - tb.min()
    fr = np.arange(1 / 40., 1 / 1.0, 0.03 / (3 * base))   # phase drift over the whole baseline < 1/3 of the shortest duration
    P = np.sort(1 / fr)
    r = model.power(P, durs, objective='snr')
    pw = r.power
    sde = (pw - np.mean(pw)) / np.std(pw)
    i = int(np.argmax(pw))
    top = []
    order = np.argsort(pw)[::-1]
    for j in order:
        if all(abs(P[j] / x['P'] - round(P[j] / x['P'])) > 0.002 and abs(x['P'] / P[j] - round(x['P'] / P[j])) > 0.002 for x in top):
            top.append(dict(P=float(P[j]), snr=float(pw[j]), sde=float(sde[j]), depth=float(r.depth[j]), dur_h=float(r.duration[j] * 24),
                            t0=float(r.transit_time[j])))
        if len(top) == 3:
            break
    return dict(label=label, n_bins=int(len(tb)), n_periods=int(len(P)), best=top[0], next=top[1:])


print('searching ...', flush=True)
srch = {}
for lab, ff, tt in [('asis', f, t), ('median1d', f_med1, t)]:
    ok = np.isfinite(ff)
    srch[lab] = bls(tt[ok], ff[ok], lab)
    srch[lab + '_flipped'] = bls(tt[ok], 2 - ff[ok], lab + ' upside down')
    print(lab, srch[lab]['best'], '| flipped best', srch[lab + '_flipped']['best'], flush=True)
res['search'] = srch

# ---------- (2) transit fit ----------
class Fit:
    def __init__(self, tt, ff, te, win=0.2):
        m = np.isfinite(ff) & (np.abs(phase(tt)) < win)
        self.t, self.f, self.te = tt[m], ff[m], te[m]
        self.groups = []
        for x in np.unique(np.round(self.te * 86400)):
            gm = np.round(self.te * 86400) == x
            ss = max(1, int(round(x / 120)))
            p = batman.TransitParams(); p.t0 = T00; p.per = P0; p.rp = 0.17; p.a = 60; p.inc = 89.8; p.ecc = 0; p.w = 90
            p.u = [0.3, 0.3]; p.limb_dark = 'quadratic'
            mod = batman.TransitModel(p, self.t[gm], supersample_factor=ss, exp_time=float(x / 86400)) if ss > 1 else batman.TransitModel(p, self.t[gm])
            self.groups.append((gm, p, mod, int(x)))
        self.ng = len(self.groups)

    def model(self, th, idx=None):
        t0, P, k, b, lrho, q1, q2 = th[:7]
        rho = 10 ** lrho
        a = (6.674e-8 * rho * (P * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
        if b >= a:
            return None
        inc = np.degrees(np.arccos(b / a))
        u1, u2 = 2 * np.sqrt(q1) * q2, np.sqrt(q1) * (1 - 2 * q2)
        out = np.empty(len(self.t))
        for gm, p, mod, _ in self.groups:
            p.t0, p.per, p.rp, p.a, p.inc, p.u = t0, P, k, a, inc, [u1, u2]
            out[gm] = mod.light_curve(p)
        return out

    def lnp(self, th):
        t0, P, k, b, lrho, q1, q2 = th[:7]
        jit = th[7:]
        if not (0 < k < 0.5 and 0 <= b < 1 + k and 0 < q1 < 1 and 0 < q2 < 1 and 0 < lrho < 3 and abs(t0 - T00) < 0.05
                and abs(P - P0) < 0.002 and np.all(jit > 0) and np.all(jit < 0.2)):
            return -np.inf
        mu = self.model(th)
        if mu is None:
            return -np.inf
        ll = 0.0
        for (gm, _, _, _), j in zip(self.groups, jit):
            r = self.f[gm] - mu[gm]
            ll += -0.5 * np.sum(r ** 2 / j ** 2 + 2 * np.log(j))
        return ll


def run_fit(lab, tt, ff, te):
    F = Fit(tt, ff, te)
    jit0 = [1.4826 * np.median(np.abs(F.f[gm] - np.median(F.f[gm]))) for gm, _, _, _ in F.groups]
    x0 = np.array([T00, P0, 0.165, 0.25, 1.7, 0.3, 0.3] + jit0)
    nd = len(x0); nw = 40
    p0 = x0 + 1e-4 * rng.standard_normal((nw, nd)) * np.r_[1, 0.01, 10, 100, 100, 100, 100, np.ones(F.ng) * 0.1]
    p0[:, 3] = np.abs(p0[:, 3])
    S = emcee.EnsembleSampler(nw, nd, F.lnp)
    tm = time.time()
    S.run_mcmc(p0, NSTEP, progress=False)
    ch = S.get_chain(discard=NSTEP // 2, thin=10, flat=True)
    try:
        tau = float(np.max(S.get_autocorr_time(discard=NSTEP // 2, quiet=True)))
    except Exception:
        tau = float('nan')
    q = lambda x: [float(v) for v in np.percentile(x, [50, 16, 84])]
    k = ch[:, 2]; b = ch[:, 3]; P = ch[:, 1]; rho = 10 ** ch[:, 4]
    a = (6.674e-8 * rho * (P * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
    T14 = P / np.pi * np.arcsin(np.sqrt(np.clip((1 + k) ** 2 - b ** 2, 0, None)) / a / np.sin(np.arccos(b / a))) * 24
    best = ch[np.argmax([F.lnp(x) for x in ch[rng.choice(len(ch), 400)]])] if False else np.median(ch, axis=0)
    out = dict(n_points=int(len(F.t)), exposures_s=[gg[3] for gg in F.groups], steps=NSTEP, walkers=nw,
               autocorr_max_steps=tau, seconds=round(time.time() - tm),
               t0=q(ch[:, 0]), P=q(P), k=q(k), depth_k2=q(k ** 2), b=q(b), rho_cgs=q(rho), T14_h=q(T14),
               Rp_earth=q(k * 0.166 * 109.08), jitter=[q(ch[:, 7 + i]) for i in range(F.ng)])
    print(lab, 'P', out['P'], 'depth', out['depth_k2'], 'T14', out['T14_h'], 'rho', out['rho_cgs'], 'tau', tau, flush=True)
    return out, F, np.median(ch, axis=0)


def odd_even(F, th):
    """Shape fixed at the median fit; depth scale fitted separately to odd and even transits (weighted LSQ)."""
    mu = F.model(th) - 1.0
    ep = np.round((F.t - th[0]) / th[1]).astype(int)
    w = np.empty(len(F.t))
    for (gm, _, _, _), j in zip(F.groups, th[7:]):
        w[gm] = 1 / j ** 2
    out = {}
    for name, sel in [('odd', ep % 2 == 1), ('even', ep % 2 == 0)]:
        x, y, ww = mu[sel], F.f[sel] - 1.0, w[sel]
        a = np.sum(ww * x * y) / np.sum(ww * x * x); ea = 1 / np.sqrt(np.sum(ww * x * x))
        out[name] = dict(scale=float(a), err=float(ea), depth=float(a * th[2] ** 2), n_transits=int(len(np.unique(ep[sel & (mu < -1e-4)]))))
    diff = out['odd']['scale'] - out['even']['scale']
    out['difference_sigma'] = float(abs(diff) / np.hypot(out['odd']['err'], out['even']['err']))
    return out


def seasons(F, th):
    mu = F.model(th) - 1.0
    w = np.empty(len(F.t))
    for (gm, _, _, _), j in zip(F.groups, th[7:]):
        w[gm] = 1 / j ** 2
    out = []
    for lo, hi, nm in [(0, 1700, '2018-19 (S1-12, 30 min)'), (1700, 2500, '2020-21 (S27-39, 10 min)'), (2500, 4000, '2023 (S61-69, 200 s)')]:
        sel = (F.t > lo) & (F.t < hi)
        if sel.sum() < 20:
            continue
        x, y, ww = mu[sel], F.f[sel] - 1.0, w[sel]
        a = np.sum(ww * x * y) / np.sum(ww * x * x); ea = 1 / np.sqrt(np.sum(ww * x * x))
        out.append(dict(season=nm, depth=float(a * th[2] ** 2), err=float(ea * th[2] ** 2)))
    return out


print('fitting ...', flush=True)
fits = {}
ok = lk
for lab, tt, ff, te in [('local', t[ok], f_local[ok], texp[ok]), ('gp', t, f_gp, texp), ('diplo', tb_d, fb_d, texp_d)]:
    out, F, th = run_fit(lab, tt, ff, te)
    out['odd_even'] = odd_even(F, th)
    out['seasons'] = seasons(F, th)
    fits[lab] = out
    np.savez_compressed(os.path.join(OUT, f'lc_{lab}_near_transit.npz'), t=F.t, f=F.f, texp=F.te)
res['fits'] = fits

# light curve near transit for TRICERATOPS (gp-cleaned, untouched by DIPLO)
m = np.abs(phase(t)) < 0.25
np.savez_compressed(os.path.join(OUT, 'lc_gp_for_triceratops.npz'), t=t[m], f=f_gp[m], s=s[m], texp=texp[m])
res['finished_utc'] = time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())
json.dump(res, open(os.path.join(OUT, 'results.json'), 'w'), indent=1)
print('done')
