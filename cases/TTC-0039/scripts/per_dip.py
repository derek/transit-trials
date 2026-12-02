"""Per-dip depth and signal-to-noise for TOI-173.01, from the light curves DIPLO used (transit.data.load).

    python scripts/per_dip.py diplo/results.json data/per_dip.json
For each predicted dip: a straight line is fitted to the light curve 0.6-2.5 dip-lengths either side of the
middle; depth = mean shortfall below that line in the middle 80% of the dip; error from the scatter outside.
A dip is listed as partial when fewer than half the expected points inside it exist.
"""
import json, sys
import numpy as np
from transit import data

TIC = 270341214
V = json.load(open(sys.argv[1]))['signals'][0]['vet']
P, t0, dur = V['P'], V['t0'], V['dur_h'] / 24
L = data.load(TIC)
t, f, s = (np.asarray(L[k], float) for k in ('t', 'f', 's'))
ok = np.isfinite(t) & np.isfinite(f)
t, f, s = t[ok], f[ok], s[ok]
rows = []
for n in range(int(np.floor((t.min() - t0) / P)), int(np.ceil((t.max() - t0) / P)) + 1):
    tc = t0 + n * P
    dt = t - tc
    near = np.abs(dt) < 2.5 * dur
    if near.sum() < 10:
        continue
    sec = int(np.median(s[near]))
    ss = s == sec
    cad = np.median(np.diff(t[ss & near])) if (ss & near).sum() > 2 else np.nan
    ins = ss & (np.abs(dt) < 0.4 * dur)
    out = ss & (np.abs(dt) > 0.6 * dur) & (np.abs(dt) < 2.5 * dur)
    exp_in = 0.8 * dur / cad if cad > 0 else np.nan
    row = dict(epoch=n, t_btjd=round(tc, 4), sector=sec, cadence_min=round(cad * 1440, 1), n_in=int(ins.sum()),
               n_out=int(out.sum()), coverage_in=round(ins.sum() / exp_in, 2) if exp_in else None)
    if ins.sum() >= 3 and out.sum() >= 6:
        c = np.polyfit(dt[out], f[out], 1)
        base_in = np.polyval(c, dt[ins])
        resid_out = f[out] - np.polyval(c, dt[out])
        d = np.mean(1 - f[ins] / base_in)
        e = np.std(resid_out) / np.sqrt(ins.sum())
        row.update(depth_ppm=round(1e6 * d), err_ppm=round(1e6 * e), snr=round(d / e, 1),
                   partial=bool(ins.sum() / exp_in < 0.5 or (np.abs(dt[out]) > 0).sum() < 6 or
                                min((dt[out] < 0).sum(), (dt[out] > 0).sum()) < 3))
    else:
        row.update(depth_ppm=None, note='too few points in or around the dip (gap)')
    rows.append(row)
good = [r for r in rows if r.get('snr')]
tot = sum(r['snr'] ** 2 for r in good)
for r in good:
    r['share_of_signal'] = round(r['snr'] ** 2 / tot, 3)
json.dump(dict(P=P, t0=t0, dur_h=V['dur_h'], method=__doc__.strip().splitlines()[3:6], dips=rows), open(sys.argv[2], 'w'), indent=1)
for r in rows: print(r)
