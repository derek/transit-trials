"""For TIC 53417999 and 192198579: refine the phase of the strongest second dip found by s02 and list its depth on
each pass (sector), plus the primary's, so one-off events can be told from repeating eclipses. Same flattening as s02."""
import json, sys, numpy as np
out = {}
for tic in (53417999, 192198579):
    r = json.load(open(f'data/eclipses_{tic}.json')); P, T0 = r['P'], r['t0']
    d = np.load(f'data/lc_{tic}.npz'); ok = np.isfinite(d['t']) & np.isfinite(d['f']) & (d['q'] == 0)
    t, f, s = d['t'][ok], d['f'][ok] / np.nanmedian(d['f'][ok]), d['s'][ok]
    ph = ((t - T0) / P) % 1
    p2 = r['real']['second_scan_best']['phase']
    mask = (np.minimum(ph, 1 - ph) * P < 0.35) | (np.abs(ph - p2) * P < 0.5)
    fl = np.empty_like(f)
    for sec in np.unique(s):
        m = s == sec
        fl[m] = f[m] / np.array([np.nanmedian(f[m][(np.abs(t[m] - x) < 1.0) & ~mask[m]]) for x in t[m]])
    sd = 1.4826 * np.nanmedian(np.abs(fl[~mask] - 1))
    grid = np.arange(p2 - 0.03, p2 + 0.03, 0.001)
    dep = [1 - np.nanmean(fl[np.abs(ph - g) * P < 0.08]) for g in grid]
    pbest = float(grid[int(np.nanargmax(dep))])
    rec = {'P': P, 't0': T0, 'second_phase': pbest, 'noise': float(sd), 'passes': []}
    n = np.floor((t - T0) / P).astype(int)
    for k in np.unique(n):
        for name, pc in (('primary', 0.0), ('second', pbest)):
            m = (n == k) & (np.abs(ph - pc) * P < 0.08) if pc else (np.round((t - T0) / P) == k) & (np.minimum(ph, 1 - ph) * P < 0.08)
            if m.sum() >= 3:
                rec['passes'].append({'which': name, 'cycle': int(k), 'sector': int(np.median(s[m])), 'n': int(m.sum()), 'depth': round(float(1 - np.nanmean(fl[m])), 5), 'err': round(float(sd / np.sqrt(m.sum())), 5)})
    out[tic] = rec
    print(tic, 'P', P, 'second phase', pbest)
    for p in rec['passes']: print('  ', p)
json.dump(out, open('data/second_check_others.json', 'w'), indent=1)
