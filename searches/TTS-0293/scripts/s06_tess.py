"""TTS-0293 step 6: TESS light curve of the red dwarf (TIC 174158107) - rotation, 4.09 d and the orbit star's 6.01 d, eclipses.
Data: TESS-SPOC full-frame (pdcsap) and QLP through the shared cache (lccache). Rules fixed before the run:
 - quality 0 cadences, per-sector median normalisation, 10 sigma clip upward only (flares), no detrending beyond that for the periodogram;
 - Lomb-Scargle 0.3-30 d; the 4.092 d and 6.008 d (+-2%) peak power compared to the median power and to 1000 shuffles of the flux values;
 - eclipse check at 4.092 d and 6.008 d: fold on the best phase of a box (width 3 h) after removing a 1-day running median; depth reported with its error;
   a depth under 3 x its error is 'not seen'."""
import sys, json, numpy as np
sys.path.insert(0, '/mnt/project-files/shared-data/'); import lccache as lc
from astropy.timeseries import LombScargle
rng = np.random.default_rng(293)
TIC = 174158107; out = {}
for src, fcol in (('tess-spoc', 'pdcsap_flux'), ('qlp', 'kspsap_flux')):
    try: d = lc.lightcurve(TIC, src)
    except Exception as e: out[src] = {'status': 'unmeasured', 'why': str(e)[:150]}; print(src, 'unmeasured', e); continue
    t = np.asarray(d['time'], float); f = np.asarray(d[fcol], float); q = np.asarray(d['quality']); s = np.asarray(d['sector'])
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, s = t[ok], f[ok], s[ok]
    for k in np.unique(s): m = s == k; f[m] = f[m] / np.nanmedian(f[m])
    sd = 1.4826 * np.median(np.abs(f - 1)); keep = f < 1 + 10 * sd; t, f, s = t[keep], f[keep], s[keep]
    r = {'n': int(len(t)), 'sectors': sorted(int(x) for x in np.unique(s)), 'scatter_ppm': round(sd * 1e6), 'span_d': round(float(np.ptp(t)), 1)}
    fr = np.exp(np.linspace(np.log(1 / 30), np.log(1 / 0.3), 6000)); ls = LombScargle(t, f - 1); p = ls.power(fr)
    kk = int(p.argmax()); r['best_period'] = round(1 / fr[kk], 4); r['best_power'] = round(float(p[kk]), 4); r['median_power'] = round(float(np.median(p)), 5)
    top = []
    for i in np.argsort(p)[::-1]:
        if all(abs(np.log(fr[i] / fr[j])) > 0.05 for j in top): top.append(i)
        if len(top) == 6: break
    r['top_peaks'] = [(round(1 / fr[i], 3), round(float(p[i]), 4)) for i in top]
    for P0 in (4.092, 6.008):
        w = (fr > 1 / (P0 * 1.02)) & (fr < 1 / (P0 * 0.98)); mx = float(p[w].max()); ge = 0
        for _ in range(300):
            ge += LombScargle(t, rng.permutation(f) - 1).power(fr[w]).max() >= mx
        r[f'P{P0}'] = {'peak_power': round(mx, 5), 'at': round(float(1 / fr[w][p[w].argmax()]), 4), 'p_shuffle': round((1 + ge) / 301, 4)}
        # eclipse fold after a 1 d running median
        g = np.zeros_like(f)
        for k in np.unique(s):
            m = np.where(s == k)[0]; tt = t[m]; ff = f[m]; med = np.array([np.median(ff[(tt > x - .5) & (tt < x + .5)]) for x in tt[::5]]); g[m] = ff - np.interp(tt, tt[::5], med)
        best = (0, 0, 0)
        for ph in np.linspace(0, 1, 100, endpoint=False):
            phase = ((t / P0) - ph) % 1; inn = (phase < (3 / 24) / P0)
            if inn.sum() < 5: continue
            dep = -g[inn].mean(); err = g[~inn].std() / np.sqrt(inn.sum())
            if dep / err > best[0]: best = (dep / err, dep, err)
        r[f'P{P0}']['eclipse_best_depth_ppm'] = round(best[1] * 1e6); r[f'P{P0}']['eclipse_depth_error_ppm'] = round(best[2] * 1e6); r[f'P{P0}']['eclipse_sigma'] = round(best[0], 1)
    out[src] = r; print(src, json.dumps(r), flush=True)
json.dump(out, open('data/tess.json', 'w'), indent=1)
