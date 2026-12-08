"""TIC 53417999: eclipse list per sector, odd/even, shape, pulsation spectrum out of eclipse, and whether the pulse
amplitude changes during the primary eclipse. Real vs upside-down shuffled control for the in-eclipse amplitude test."""
import json, numpy as np
from astropy.timeseries import LombScargle
P, T0 = 14.655334112974495, 1468.8375113492573
d = np.load('data/lc_53417999.npz')
ok = np.isfinite(d['t']) & np.isfinite(d['f']) & (d['q'] == 0)
t, f, s = d['t'][ok], d['f'][ok], d['s'][ok]
f = f / np.nanmedian(f)
res = {}
for sec in np.unique(s):
    m = s == sec
    dt = np.median(np.diff(t[m])) * 1440
    res[f's{sec}_cadence_min'] = round(float(dt), 1); res[f's{sec}_n'] = int(m.sum())
ph = ((t - T0) / P + 0.5) % 1 - 0.5          # primary at 0
pp = ((t - T0) / P) % 1
# eclipse windows
prim = np.abs(ph * P) < 0.45
sec_ = np.abs(pp - 0.461) * P < 0.35
out = ~prim & ~sec_
# per sector depth of primary / secondary vs local out-of-eclipse median
for sec in np.unique(s):
    m = s == sec
    base = np.nanmedian(f[m & out])
    core = m & (np.abs(ph * P) < 0.12)
    sc = m & (np.abs(pp - 0.461) * P < 0.12)
    res[f's{sec}'] = dict(base=float(base), prim_n=int(core.sum()), prim_depth=float(1 - np.nanmean(f[core]) / base) if core.sum() else None,
                          sec_n=int(sc.sum()), sec_depth=float(1 - np.nanmean(f[sc]) / base) if sc.sum() else None,
                          events_prim=sorted({int(np.round((x - T0) / P)) for x in t[core]}), events_sec=sorted({int(np.floor((x - T0) / P)) for x in t[sc]}))
# eclipse duration / profile (bin 1 h around primary)
x = ph * P * 24
prof = []
for b in np.arange(-12, 12, 1.0):
    mm = (x >= b) & (x < b + 1)
    prof.append((float(b + .5), int(mm.sum()), float(np.nanmedian(f[mm])) if mm.sum() else None))
res['primary_profile_1h'] = prof
x2 = (pp - 0.461) * P * 24
res['secondary_profile_1h'] = [(float(b + .5), int(((x2 >= b) & (x2 < b + 1)).sum()), float(np.nanmedian(f[(x2 >= b) & (x2 < b + 1)])) if ((x2 >= b) & (x2 < b + 1)).sum() else None) for b in np.arange(-12, 12, 1.0)]
# pulsation spectrum, out of eclipse, high-pass by 1-d running median per sector
def hp(t, f, s, win=1.0):
    o = np.empty_like(f)
    for sec in np.unique(s):
        m = s == sec
        tt, ff = t[m], f[m]
        o[m] = ff - np.array([np.nanmedian(ff[np.abs(tt - a) < win / 2]) for a in tt])
    return o
r = hp(t, f, s)
for sec in np.unique(s):
    m = (s == sec) & out
    fr = np.linspace(0.5, 0.5 / (np.median(np.diff(t[m])) ), 6000)
    pw = LombScargle(t[m], r[m]).power(fr, normalization='psd')
    amp = np.sqrt(4 * pw / m.sum())
    top = np.argsort(amp)[::-1]
    peaks = []
    for i in top:
        if all(abs(fr[i] - q[0]) > 0.3 for q in peaks):
            peaks.append((float(fr[i]), float(amp[i])))
        if len(peaks) == 5: break
    res[f's{sec}_peaks_cpd_amp'] = peaks
    res[f's{sec}_nyquist_cpd'] = float(0.5 / np.median(np.diff(t[m])))
    res[f's{sec}_rms_outecl_ppt'] = float(1e3 * np.nanstd(r[m]))
    # amplitude vs eclipse: rms of residual out of eclipse vs inside primary core
    core = (s == sec) & (np.abs(ph * P) < 0.15)
    res[f's{sec}_rms_incore_ppt'] = float(1e3 * np.nanstd(r[core])) if core.sum() > 5 else None
    res[f's{sec}_n_core'] = int(core.sum())
json.dump(res, open('data/analysis.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in res.items() if 'profile' not in k}, indent=1, default=float))
print(res['primary_profile_1h']); print(res['secondary_profile_1h'])
