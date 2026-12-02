"""Time each TESS dip of TOI-2670.01 in the full-frame images (information only; changes no test).

Why: DIPLO reads SPOC light curves only (Sectors 35 and 62, 3 dips). TESS also imaged the star in Sectors 8, 89,
109 and 110, and the stacked movie hinted that the 2025 dips arrive early. For every sector TESScut has, this
sums the star's 3x3 pixels (median background removed), and for each predicted dip fits a straight line to the
data 0.3-0.8 d either side plus a box of the fitted length (3.54 h) whose depth and centre are free. The centre is
found on a 1-minute grid; its error is where chi^2 rises by 1 (scaled by the reduced chi^2 when above 1).
A dip with fewer than 60% of its points, one whose box depth is under 3 sigma, or one whose best centre lands
at the edge of the +-6 h search window is not timed (not measured). Errors are rough (1-minute grid floor);
Fewer than 80% of the expected points within one dip length of the predicted time is a gap. A window whose background (5th to 95th percentile) changes by more than 10% is scattered light: not measured.

    python searches/TTS-0136/scripts/ffi_timing.py searches/TTS-0136/data/deep.json OUT.json
"""
import json, sys
import numpy as np
from astropy.io import fits
import lccache as lc

TIC = 190721237
fit = json.load(open(sys.argv[1]))['details']['fit']
P, T0, DUR = fit['P'], fit['t0'], fit['T14_h'] / 24
cuts = lc.tesscut(TIC)
out = dict(P=P, t0=T0, dur_d=DUR, source='MAST TESScut 15x15 via lccache; ephemeris from searches/TTS-0136/data/deep.json',
           sectors=sorted(cuts), dips=[])
for s, path in sorted(cuts.items()):
    with fits.open(path) as h:
        d = h[1].data
        t = d['TIME']; fl = d['FLUX'].astype(float); q = d['QUALITY']
    n = fl.shape[1]; c = n // 2
    bkg = np.nanmedian(fl.reshape(len(t), -1), axis=1)
    ap = np.nansum(fl[:, c - 1:c + 2, c - 1:c + 2], axis=(1, 2)) - 9 * bkg
    good = np.isfinite(t) & np.isfinite(ap) & (q == 0) & (ap > 0)
    t, ap, bkg = t[good], ap[good], bkg[good]
    if len(t) < 100:
        continue
    cad = np.median(np.diff(t))
    ns = np.arange(np.ceil((t.min() - T0) / P), np.floor((t.max() - T0) / P) + 1)
    for nn in ns:
        tc = T0 + nn * P
        w = np.abs(t - tc) < 0.8
        if w.sum() < 0.6 * 1.6 / cad:
            out['dips'].append(dict(sector=int(s), n=int(nn), t_pred=float(tc), status='not measured: gap')); continue
        tt, ff = t[w], ap[w] / np.median(ap[w])
        bswing = float((np.percentile(bkg[w], 95) - np.percentile(bkg[w], 5)) / np.median(bkg[w]))
        oot = np.abs(tt - tc) > 0.3
        A = np.vstack([np.ones(oot.sum()), tt[oot] - tc]).T
        cf, *_ = np.linalg.lstsq(A, ff[oot], rcond=None)
        ff = ff / (cf[0] + cf[1] * (tt - tc))
        sig = np.std(ff[oot])
        grid = tc + np.arange(-0.25, 0.2501, 1 / 1440)
        chi = []
        for tm in grid:
            inn = np.abs(tt - tm) < DUR / 2
            if inn.sum() < 3:
                chi.append(np.inf); continue
            dep = 1 - ff[inn].mean()
            m = np.where(inn, 1 - dep, 1.0)
            chi.append(np.sum(((ff - m) / sig) ** 2))
        chi = np.array(chi); i = int(np.argmin(chi)); tm = grid[i]
        inn = np.abs(tt - tm) < DUR / 2
        dep = 1 - ff[inn].mean(); dep_e = sig / np.sqrt(inn.sum())
        red = chi[i] / max(len(tt) - 3, 1)
        ok = chi <= chi[i] + max(red, 1.0)
        lo, hi = grid[ok].min(), grid[ok].max()
        cover = inn.sum() / (DUR / cad)
        cover_pred = (np.abs(tt - tc) < DUR).sum() / (2 * DUR / cad)   # data around the predicted time
        row = dict(sector=int(s), n=int(nn), t_pred=float(tc), t_mid=float(tm), err_min=float((hi - lo) / 2 * 1440),
                   o_minus_c_min=float((tm - tc) * 1440), depth_ppm=float(dep * 1e6), depth_err_ppm=float(dep_e * 1e6),
                   cadence_s=float(round(cad * 86400)), coverage=float(cover), coverage_predicted=float(cover_pred), background_swing=bswing)
        row['err_min'] = max(row['err_min'], 1.0)          # the 1-minute grid step is the floor
        if bswing > 0.10:
            row['status'] = 'not measured: scattered light (background changes by more than 10% in the window)'
        elif cover_pred < 0.8:
            row['status'] = 'not measured: a data gap within one dip length of the predicted time'
        elif abs(tm - tc) > 0.2:
            row['status'] = 'not measured: best centre at the edge of the search window (no clear dip)'
        elif dep / dep_e >= 3 and cover >= 0.6:
            row['status'] = 'timed'
        else:
            row['status'] = 'not measured: dip under 3 sigma or partly covered'
        out['dips'].append(row)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for r in out['dips']:
    print(r)
