"""TIC 165428213: per-eclipse depths, odd/even, duration, and a scan for a second (shallower) eclipse at every phase.
Light curve: TESS-SPOC (data/lc_165428213.npz from s01). Ephemeris from Gaia DR4 / TTS-0165 (P 24.385158 d, t0 1920.7768).
Flattening: running median, 2.0 d window, with the predicted eclipses masked. Same code on the upside-down curve."""
import json, sys, numpy as np
tic = int(sys.argv[1]) if len(sys.argv) > 1 else 165428213
P = float(sys.argv[2]) if len(sys.argv) > 2 else 24.385158419872177
T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 1920.776820554116
DUR = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
d = np.load(f'data/lc_{tic}.npz')
ok = np.isfinite(d['t']) & np.isfinite(d['f']) & (d['q'] == 0)
t, f, s = d['t'][ok], d['f'][ok], d['s'][ok]
f = f / np.nanmedian(f)

def flatten(t, f, mask, win=2.0):
    out = np.empty_like(f)
    for sec in np.unique(s):
        m = s == sec
        tt, ff, mm = t[m], f[m], mask[m]
        trend = np.array([np.nanmedian(ff[(np.abs(tt - x) < win / 2) & ~mm]) if np.any((np.abs(tt - x) < win / 2) & ~mm) else np.nan for x in tt])
        out[m] = ff / trend
    return out

ph = ((t - T0) / P + 0.5) % 1 - 0.5
in_ecl = np.abs(ph * P) < DUR
res = {'tic': tic, 'P': P, 't0': T0, 'sectors': sorted(map(int, np.unique(s)))}
for label, flux in [('real', f), ('upside_down', 2 - f)]:
    fl = flatten(t, flux, in_ecl)
    sd = 1.4826 * np.nanmedian(np.abs(fl[~in_ecl] - np.nanmedian(fl[~in_ecl])))
    n = np.round((t - T0) / P).astype(int)
    ev = []
    for k in np.unique(n[in_ecl]):
        m = (n == k) & (np.abs(ph * P) < DUR / 3)
        if m.sum() < 20:
            continue
        dep = 1 - np.nanmean(fl[m]); err = sd / np.sqrt(m.sum())
        ev.append({'epoch': int(k), 'tmid': float(T0 + k * P), 'sector': int(np.median(s[m])), 'n': int(m.sum()), 'depth': float(dep), 'err': float(err)})
    # second-eclipse scan: box of DUR/2 half-width at phases 0.05..0.95
    scan = []
    for p0 in np.arange(0.05, 0.951, 0.005):
        pp = ((t - T0) / P) % 1
        m = np.abs(pp - p0) * P < DUR / 2
        if m.sum() < 30:
            continue
        scan.append((float(p0), float(1 - np.nanmean(fl[m])), float(sd / np.sqrt(m.sum())), int(m.sum())))
    scan = np.array(scan)
    snr = scan[:, 1] / scan[:, 2]
    best = int(np.argmax(snr))
    odd = [e for e in ev if e['epoch'] % 2]; even = [e for e in ev if not e['epoch'] % 2]
    w = lambda L: (float(np.average([e['depth'] for e in L], weights=[1 / e['err'] ** 2 for e in L])), float(1 / np.sqrt(sum(1 / e['err'] ** 2 for e in L)))) if L else (None, None)
    res[label] = {'noise_per_point': float(sd), 'events': ev, 'odd': w(odd), 'even': w(even),
                  'second_scan_best': {'phase': scan[best, 0], 'depth': scan[best, 1], 'err': scan[best, 2], 'snr': float(snr[best])},
                  'second_scan_snr_p95': float(np.percentile(snr, 95)), 'phase05': {'depth': float(scan[np.argmin(abs(scan[:, 0] - 0.5)), 1]), 'err': float(scan[np.argmin(abs(scan[:, 0] - 0.5)), 2])}}
    # duration: points below half depth in fold around primary
    if label == 'real':
        mm = np.abs(ph * P) < 1.0
        x, y = ph[mm] * P * 24, fl[mm]
        bins = np.arange(-24, 24.01, 1.0)
        prof = [(float(b + 0.5), float(np.nanmedian(y[(x >= b) & (x < b + 1)])), int(((x >= b) & (x < b + 1)).sum())) for b in bins[:-1]]
        res['profile_h'] = prof
        dmax = np.nanmax([1 - p[1] for p in prof if p[2] > 5])
        res['fwhm_h'] = float(sum(1 for p in prof if p[2] > 5 and 1 - p[1] > dmax / 2))
        np.savez_compressed(f'data/fold_{tic}.npz', phase_h=x, flux=y)
json.dump(res, open(f'data/eclipses_{tic}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'profile_h'}, indent=1)[:3500])
