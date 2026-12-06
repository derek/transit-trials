"""C-0006 / H-0193 follow-up: TIC 194923900. Per-sector unflattened light curve, Lomb-Scargle with prewhitening
(harmonic check), fold at 1.017 d (Gaia P) and 2.034 d, compare the two minima and two maxima of the 2P fold."""
import json, numpy as np
from astropy.timeseries import LombScargle
from transit import data
TIC = 194923900
import sys; sys.path.insert(0, 'scripts'); from qlp_load import load
L, SRC = load(TIC); g = data.good(L)
t, f, sec = L['t'][g], L['f'][g], L['s'][g]
print('source', SRC)
out = {'tic': TIC, 'source': SRC, 'sectors': {}}
def prewhiten(t, y, n=6, fmin=0.05, fmax=24):
    fr = np.linspace(fmin, fmax, 200000); res = y.copy(); peaks = []
    for k in range(n):
        ls = LombScargle(t, res); p = ls.power(fr); i = np.argmax(p); nu = fr[i]
        m = ls.model(t, nu); amp = (m.max() - m.min()) / 2
        peaks.append(dict(freq=float(nu), period=float(1/nu), semi_amp_ppm=float(amp*1e6), power=float(p[i]))); res = res - m + np.median(m)
    return peaks, res
secs = np.unique(sec)
for s in list(secs) + ['all']:
    m = np.ones_like(t, bool) if s == 'all' else sec == s
    tt = t[m]
    ff = np.concatenate([f[(sec == q) & m] / np.nanmedian(f[(sec == q) & m]) - 1 for q in secs if ((sec == q) & m).any()])
    tt = np.concatenate([t[(sec == q) & m] for q in secs if ((sec == q) & m).any()])
    peaks, res = prewhiten(tt, ff)
    out['sectors'][str(s)] = dict(n=int(m.sum()), span=float(tt.max()-tt.min()), cadence_min=float(np.median(np.diff(tt))*1440),
                                  rms_ppm=float(np.std(ff)*1e6), resid_rms_ppm=float(np.std(res)*1e6), peaks=peaks)
    print(s, m.sum(), 'cad %.1f min' % (np.median(np.diff(tt))*1440), 'rms', round(np.std(ff)*1e6), 'resid', round(np.std(res)*1e6))
    for p in peaks: print('   P=%.6f d  f=%.4f c/d  semi-amp %.0f ppm  pow %.3f' % (p['period'], p['freq'], p['semi_amp_ppm'], p['power']))
json.dump(out, open('data/lc_analysis.json', 'w'), indent=1)
np.save('data/lc.npy', np.stack([t, f, sec]))
