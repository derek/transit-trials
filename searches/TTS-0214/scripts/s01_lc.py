"""C-0005 follow-up: TIC 92025383. Per-sector raw PDCSAP (no flattening), Lomb-Scargle with prewhitening,
fold at P and 2P, odd/even halves at 2P, rise/fall asymmetry, sector-to-sector period/amplitude."""
import json, numpy as np
from astropy.timeseries import LombScargle
from transit import data
TIC = 92025383
L = data.load(TIC); g = data.good(L)
t, f, sec = L['t'][g], L['f'][g], L['s'][g]
print('keys', list(L.keys()))
out = {'tic': TIC, 'sectors': {}}
def prewhiten(t, y, n=6, fmin=0.5, fmax=60):
    fr = np.linspace(fmin, fmax, 200000); res = y.copy(); peaks = []
    for k in range(n):
        ls = LombScargle(t, res); p = ls.power(fr); i = np.argmax(p); nu = fr[i]
        m = ls.model(t, nu); amp = (m.max() - m.min()) / 2
        peaks.append(dict(freq=float(nu), period=float(1/nu), semi_amp_ppm=float(amp*1e6), power=float(p[i]))); res = res - m + np.median(m)
    return peaks, res
secs = np.unique(sec)
for s in list(secs) + ['all']:
    m = np.ones_like(t, bool) if s == 'all' else sec == s
    tt, ff = t[m], f[m] / np.nanmedian(f[m]) - 1
    peaks, res = prewhiten(tt, ff)
    out['sectors'][str(s)] = dict(n=int(m.sum()), span=float(tt.max()-tt.min()), rms_ppm=float(np.std(ff)*1e6), resid_rms_ppm=float(np.std(res)*1e6), peaks=peaks)
    print(s, m.sum(), 'rms', round(np.std(ff)*1e6), 'resid', round(np.std(res)*1e6))
    for p in peaks: print('   P=%.6f d  f=%.4f c/d  semi-amp %.0f ppm  pow %.3f' % (p['period'], p['freq'], p['semi_amp_ppm'], p['power']))
# folds on all data with the main period
P = out['sectors']['all']['peaks'][0]['period']; ff = np.concatenate([f[sec == s] / np.nanmedian(f[sec == s]) - 1 for s in secs]); tt = np.concatenate([t[sec == s] for s in secs])
def binfold(per, nb):
    ph = ((tt - tt.min()) / per) % 1; b = np.floor(ph * nb).astype(int)
    return np.array([np.nanmedian(ff[b == i]) for i in range(nb)]), np.array([np.nanstd(ff[b == i]) / np.sqrt((b == i).sum()) for i in range(nb)])
y1, e1 = binfold(P, 50); y2, e2 = binfold(2 * P, 100)
# put minimum at phase 0 for the 2P fold, compare the two halves
i0 = np.argmin(y2); y2r = np.roll(y2, -i0); e2r = np.roll(e2, -i0)
h1, h2 = y2r[:50], y2r[50:]; dh = h1 - h2; eh = np.hypot(e2r[:50], e2r[50:])
out['fold'] = dict(P=P, fold_P_ppm=[float(x*1e6) for x in y1], fold_2P_ppm=[float(x*1e6) for x in y2r], fold_2P_err_ppm=[float(x*1e6) for x in e2r])
min1, min2 = h1[0], h2[0]; emin = np.hypot(e2r[0], e2r[50])
mx1, mx2 = h1.max(), h2.max(); i1, i2 = np.argmax(h1), np.argmax(h2)
out['oddeven'] = dict(min_depth_ppm=[float(min1*1e6), float(min2*1e6)], min_diff_sigma=float(abs(min1-min2)/emin),
    max_ppm=[float(mx1*1e6), float(mx2*1e6)], max_diff_sigma=float(abs(mx1-mx2)/np.hypot(e2r[i1], e2r[50+i2])),
    halves_chi2=float(np.sum((dh/eh)**2)), halves_dof=50)
# asymmetry: in the P fold, fraction of cycle spent rising from min to max
imin, imax = np.argmin(y1), np.argmax(y1); rise = ((imax - imin) % 50) / 50
out['shape'] = dict(rise_fraction=float(rise), peak_to_peak_ppm=float((y1.max()-y1.min())*1e6))
print(json.dumps({k: out[k] for k in ('oddeven', 'shape')}, indent=1))
json.dump(out, open('data/lc_analysis.json', 'w'), indent=1)
