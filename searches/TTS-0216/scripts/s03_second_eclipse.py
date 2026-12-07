"""TIC 165428213: is the shallow dip at phase ~0.31 a second eclipse? Depth of each pass, by sector, and its shape.
Same flattening as s02 (2 d running median, primary eclipses masked)."""
import json, numpy as np
P, T0, DUR = 24.385158419872177, 1920.776820554116, 0.6
d = np.load('data/lc_165428213.npz'); ok = np.isfinite(d['t']) & np.isfinite(d['f']) & (d['q'] == 0)
t, f, s = d['t'][ok], d['f'][ok] / np.nanmedian(d['f'][ok]), d['s'][ok]
ph = ((t - T0) / P) % 1
res = {}
for p0 in [0.31, 0.3177]:
    # refine phase with a fine scan
    mask = (np.abs(((t - T0) / P + 0.5) % 1 - 0.5) * P < DUR) | (np.abs(ph - p0) * P < 0.8)
    fl = np.empty_like(f)
    for sec in np.unique(s):
        m = s == sec
        fl[m] = f[m] / np.array([np.nanmedian(f[m][(np.abs(t[m] - x) < 1.0) & ~mask[m]]) for x in t[m]])
    sd = 1.4826 * np.nanmedian(np.abs(fl[~mask] - 1))
    x = (ph - p0) * P * 24
    prof = [(b + 0.5, float(np.nanmedian(fl[(x >= b) & (x < b + 1)])), int(((x >= b) & (x < b + 1)).sum())) for b in range(-20, 20)]
    passes = []
    n = np.floor((t - T0) / P).astype(int)
    for k in np.unique(n):
        m = (n == k) & (np.abs(x) < 3)
        if m.sum() > 10:
            passes.append({'cycle': int(k), 'sector': int(np.median(s[m])), 'n': int(m.sum()), 'depth': float(1 - np.nanmean(fl[m])), 'err': float(sd / np.sqrt(m.sum()))})
    res[str(p0)] = {'profile_h': prof, 'passes': passes, 'noise': float(sd)}
    for p in prof: print('%5.1f %.5f %d' % p)
    for p in passes: print(p)
json.dump(res, open('data/second_eclipse_165428213.json', 'w'), indent=1)
