"""BB Men: time the binary's eclipses in Gaia DR4 epoch photometry (2014-2020, before TESS) and compare the
result with what each TESS-only timing model (TTS-0091) predicts for those years.

Inputs: TESS 2-minute SPOC light curves of sectors 61 and 62 (MAST), used only to build the light-curve shape and
to tie this script to TTS-0091's clock; Gaia DR4 G-band epoch photometry (ESA DataLink); TTS-0091's per-sector
eclipse times (searches/TTS-0091/data/eclipse_times_by_sector.txt).
Clock: TTS-0091 measured times against P = 0.2577053 d and a zero point t0 taken from its own template (not saved).
We rebuild that zero point from sector 61, where TTS-0091 found the primary eclipse 50.4 s early, and check it on
sector 62 (TTS-0091: 66.4 s early). Gaia times are days since 2010.0 (TCB): BTJD = t - 1802.5. The TCB-TDB offset
(~20 s in 2017) is far below the effects compared here and is ignored.
Usage: python3 s02_gaia_timing.py TESS_DIR GAIA_EPOCH_CSV TTS0091_TIMES OUT_JSON"""
import sys, json
import numpy as np
from astropy.io import fits
from scipy.interpolate import interp1d

P = 0.2577053
tdir, gcsv, ttimes, out = sys.argv[1:5]


def tess(path):
    d = fits.getdata(path, 1)
    k = (d['QUALITY'] == 0) & np.isfinite(d['PDCSAP_FLUX']) & np.isfinite(d['TIME'])
    t, f = d['TIME'][k], d['PDCSAP_FLUX'][k]
    return t, f / np.median(f)


def template(t, f, nb=200):
    ph = (t / P) % 1; b = (ph * nb).astype(int)
    tm = np.array([np.median(f[b == i]) for i in range(nb)])
    c = (np.arange(nb) + 0.5) / nb
    return interp1d(np.r_[c - 1, c, c + 1], np.r_[tm, tm, tm], kind='cubic'), c, tm


def shift_fit(t, f, tmpl, ref, half=0.5, n=2001, w=None):
    """Best time shift d (days) so that f ~ a + b*tmpl(((t-d)/P)%1); grid over +-half*P around ref."""
    w = np.ones_like(f) if w is None else w
    sh = ref + np.linspace(-half * P, half * P, n); chi = []
    for d in sh:
        m = tmpl(((t - d) / P) % 1)
        A = np.vstack([np.ones_like(m), m]).T
        co, *_ = np.linalg.lstsq(A * w[:, None], f * w, rcond=None)
        chi.append(np.sum(((f - A @ co) * w) ** 2))
    chi = np.array(chi); j = int(np.argmin(chi))
    j0, j1 = max(j - 4, 0), min(j + 5, n)
    pp = np.polyfit(sh[j0:j1], chi[j0:j1], 2); best = -pp[1] / (2 * pp[0])
    return best, chi[j], pp[0], sh, chi


# 1. shape and clock from sector 61
t61, f61 = tess(f'{tdir}/s61.fits')
tm61, c, tm = template(t61, f61)
ph_min = c[np.argmin(tm)]
fine = np.linspace(ph_min - 0.02, ph_min + 0.02, 4001); ph_min = fine[np.argmin(tm61(fine))]
# primary minimum at phase ph_min of (t/P)%1; TTS-0091: sector-61 primary is 50.4 s early vs its clock
t0 = ph_min * P + 50.4 / 86400.0
oc = lambda d: ((d - t0) / P + 0.5) % 1 * P * 86400 - P * 86400 / 2   # shift (days) -> O-C seconds vs TTS-0091 clock
# 2. check the tie on sector 62 (expect about -66.4 s for the primary)
t62, f62 = tess(f'{tdir}/s62.fits')
w62 = np.abs((((t62 - ph_min * P) / P) + 0.5) % 1 - 0.5) < 0.15
d62, *_ = shift_fit(t62[w62], f62[w62], tm61, 0.0, half=0.05, n=1001)
check62 = float(oc(ph_min * P + d62))

# 3. Gaia DR4 G-band epoch photometry
import csv
G = [r for r in csv.DictReader(open(gcsv)) if r['g_obs_time'] and r['g_flux']]
tg = np.array([float(r['g_obs_time']) for r in G]) - 1802.5
fg = np.array([float(r['g_flux']) for r in G]); eg = np.array([float(r['g_flux_error']) for r in G])
fg, eg = fg / np.median(fg), eg / np.median(fg)
res = {}
keep = np.ones(len(tg), bool)
for it in range(3):   # clip >5-sigma outliers after a first fit (same rule for every subset)
    d, chimin, curv, sh, chi = shift_fit(tg[keep], fg[keep], tm61, 0.0, half=0.5, n=4001)
    m = tm61(((tg - d) / P) % 1); A = np.vstack([np.ones_like(m), m]).T
    co, *_ = np.linalg.lstsq(A[keep], fg[keep], rcond=None); r = fg - A @ co
    s = 1.4826 * np.median(np.abs(r[keep] - np.median(r[keep])))
    keep = np.abs(r) < 5 * s


def timed(sel, label):
    d, chimin, curv, sh, chi = shift_fit(tg[sel], fg[sel], tm61, 0.0, half=0.5, n=4001)
    n = int(sel.sum()); s2 = chimin / (n - 3)
    err = np.sqrt(s2 / curv)  # delta-chi2 = s2 (reduced chi2 scaling)
    # second-best minimum elsewhere in phase (a wrong-cycle or wrong-eclipse fit would show as a close rival)
    far = np.abs(((sh - d) / P + 0.5) % 1 - 0.5) > 0.1
    rival = float(np.min(chi[far]) / chimin)
    res[label] = dict(n=n, btjd_mid=float(np.median(tg[sel])), year=float(2010 + (np.median(tg[sel]) + 1802.5) / 365.25),
                      btjd_range=[float(tg[sel].min()), float(tg[sel].max())],
                      oc_s=float(oc(d + ph_min * P)),   # template minimum sits at phase ph_min, so the minimum time is d + ph_min*P
 err_s=float(err * 86400), rms_frac=float(np.sqrt(s2)),
                      rival_chi2_ratio=rival)


timed(keep, 'gaia_all')
mid = np.median(tg[keep])
timed(keep & (tg < mid), 'gaia_first_half'); timed(keep & (tg >= mid), 'gaia_second_half')
# independent check: Gaia DR4's own eclipsing-binary fit (vari_eclipsing_binary) puts the primary minimum at
# reference_time + derived_primary_ecl_phase / frequency
tg_eb = 2693.798115 + 0.704422 / 3.880428 - 1802.5
res['gaia_dr4_eb_catalogue'] = dict(btjd=float(tg_eb), oc_s=float(oc(tg_eb)), phase_error_s=float(0.003073 / 3.880428 * 86400))
res['clock'] = dict(P=P, t0_btjd_phase=float(t0), sector62_primary_oc_s=check62, sector62_tts0091_s=-66.4,
                    gaia_points=len(tg), gaia_points_kept=int(keep.sum()))

# 4. what each TESS-only model from TTS-0091 predicts at the Gaia epochs
R = [l.split() for l in open(ttimes)]
by = {}
for sec, src, br, tmid, o, e in R: by.setdefault(int(sec), {})[br] = (float(tmid), float(o), float(e))
rows = [(d['pri'][0], (d['pri'][1] + d['sec'][1]) / 2, abs(d['pri'][1] - d['sec'][1]) / 2, np.hypot(d['pri'][2], d['sec'][2]) / 2)
        for s, d in sorted(by.items()) if 'pri' in d and 'sec' in d]
t, y, h, e = np.array(rows).T
sig = np.hypot(e, np.sqrt(np.mean(h ** 2))); x = (t - 2600) / 1000
pred = {}
for label in ('gaia_all', 'gaia_first_half', 'gaia_second_half'):
    xg = (res[label]['btjd_mid'] - 2600) / 1000; pr = {}
    for deg, name in ((1, 'steady_period'), (2, 'steady_period_change'), (3, 'cubic')):
        cf = np.polyfit(x, y, deg, w=1 / sig); pr[name] = float(np.polyval(cf, xg))
    Po = 1871.2256550335217   # TTS-0091 best cycle, kept fixed (not re-picked here)
    X = lambda xx, tt: np.vstack([np.ones_like(xx), xx, xx ** 2, np.sin(2 * np.pi * tt / Po), np.cos(2 * np.pi * tt / Po)]).T
    cf, *_ = np.linalg.lstsq(X(x, t) / sig[:, None], y / sig, rcond=None)
    pr['parabola_plus_cycle'] = float((X(np.array([xg]), np.array([res[label]['btjd_mid']])) @ cf)[0])
    pred[label] = pr
res['tess_model_predictions_s'] = pred
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps(res, indent=1))
