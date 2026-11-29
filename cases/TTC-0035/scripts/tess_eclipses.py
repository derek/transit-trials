#!/usr/bin/env python3
"""Find and time every eclipse of TIC 454140642 in the TESS light curves (sectors 5, 32 and 98).

    python3 cases/TTC-0035/scripts/tess_eclipses.py     # writes data/tess_eclipses.csv and data/tess_lc.npz

In plain words: we look for every dip in the TESS light curve deeper than 3%, and time its middle by fitting a
smooth, symmetric dip shape (depth, width, sharpness, middle, and a straight baseline) to the points within
0.3 days. Sector 5 has only the full-frame light curve (one point every 30 minutes); sectors 32 and 98 have
2-minute light curves (SPOC). Data come through the shared cache (lccache). Which pair made each dip is decided
afterwards (scripts/compare.py), by the nearest eclipse of the published model.
"""
import os
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CASE))
sys.path.insert(0, os.environ.get('LCCACHE_DIR', '/mnt/project-files/shared-data'))
sys.path.insert(1, os.path.join(ROOT, 'tools'))
import lccache as lc  # noqa: E402

TIC = 454140642
HALF = 0.3            # days either side of a dip used in its fit
LIMIT = 0.97          # a dip must reach below this normalised brightness


def shape(p, t):
    tc, depth, width, k, c0, c1 = p
    return (c0 + c1 * (t - tc)) * (1 - depth * np.exp(-np.abs((t - tc) / width) ** k))


def fit_dip(t, f, e, guess):
    p0 = [guess, 1 - f.min(), 0.08, 2.0, 1.0, 0.0]
    r = least_squares(lambda p: (shape(p, t) - f) / e, p0,
                      bounds=([guess - 0.1, 0.005, 0.01, 1.0, 0.9, -1], [guess + 0.1, 0.5, 0.3, 8, 1.1, 1]))
    J = r.jac
    chi2 = (r.fun ** 2).sum() / max(len(t) - 6, 1)
    try:
        cov = np.linalg.inv(J.T @ J) * max(chi2, 1)
        err = float(np.sqrt(cov[0, 0]))
    except np.linalg.LinAlgError:
        err = np.nan
    return r.x, err, chi2


def series():
    """(sector, time BTJD, normalised flux, error, cadence label) for each sector, best light curve first."""
    out = []
    two = lc.lightcurve(TIC, 'spoc2min').good()
    ffi = lc.lightcurve(TIC, 'tess-spoc').good()
    for d, cad in ((two, '2min'), (ffi, '30min')):
        sec = np.asarray(d['sector'])
        for s in sorted(set(sec.tolist())):
            if cad == '30min' and s in set(np.asarray(two['sector']).tolist()):
                continue
            m = (sec == s) & np.isfinite(np.asarray(d['pdcsap_flux']))
            t = np.asarray(d['time'])[m]; f = np.asarray(d['pdcsap_flux'])[m]; e = np.asarray(d['pdcsap_flux_err'])[m]
            med = np.nanmedian(f)
            out.append((int(s), t, f / med, e / med, cad))
    return sorted(out, key=lambda x: x[0])


def main():
    rows, keep = [], {}
    for s, t, f, e, cad in series():
        keep[f's{s}_t'], keep[f's{s}_f'] = t, f
        idx = np.where(f < LIMIT)[0]
        groups = np.split(idx, np.where(np.diff(t[idx]) > 0.15)[0] + 1) if len(idx) else []
        for g in groups:
            if len(g) < 2:
                continue
            k = g[np.argmin(f[g])]
            w = np.abs(t - t[k]) < HALF
            if w.sum() < 10:
                continue
            p, err, chi2 = fit_dip(t[w], f[w], e[w], t[k])
            near_gap = (t[w].min() > t[k] - HALF + 0.05) or (t[w].max() < t[k] + HALF - 0.05)
            rows.append((s, cad, p[0], err, p[1], p[2], chi2, int(w.sum()), int(near_gap)))
    with open(os.path.join(CASE, 'data', 'tess_eclipses.csv'), 'w') as fh:
        fh.write('sector,cadence,btjd,err_d,depth,width_d,red_chi2,n_points,cut_by_gap\n')
        for r in rows:
            fh.write(f'{r[0]},{r[1]},{r[2]:.5f},{r[3]:.5f},{r[4]:.4f},{r[5]:.4f},{r[6]:.2f},{r[7]},{r[8]}\n')
    np.savez_compressed(os.path.join(CASE, 'data', 'tess_lc.npz'), **keep)
    print(len(rows), 'dips')


if __name__ == '__main__':
    main()
