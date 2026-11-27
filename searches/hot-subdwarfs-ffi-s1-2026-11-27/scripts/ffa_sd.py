"""FFA (riptide) periodic dip search on one sector, adapted from the white-dwarf run (ffa.py) to hot
subdwarfs (R ~ 0.2 Rsun, M ~ 0.47 Msun). A body on a central transit crosses in ~28 P^(1/3) min (P in d);
shortest box allowed = 0.3 of that (grazing), dmin(P) = max(2, 8.4 P^(1/3)) min; longest box = 84 P^(1/3) min
(a red-dwarf companion), at most 25% of the period. Phase bins are half the shortest box.
Full-frame version (hot-subdwarfs-ffi-s1): the cadence CAD is passed per sector (10 min or 200 s) and the
phase bin is never shorter than one cadence."""
import numpy as np
from riptide import TimeSeries, ffa_search
CAD = 2.0 / 1440.0
PMIN, PMAX = 0.05, 5.0

def dmin_min(P):
    return max(2.0, 8.4 * P ** (1 / 3))

def wmax_min(P):
    return min(84.0 * P ** (1 / 3), 0.25 * P * 1440)

def uniform(t, y, s, cad=CAD):
    i = np.round((t - t[0]) / cad).astype(int)
    z = np.zeros(i.max() + 1, np.float32); m = np.zeros(i.max() + 1, bool)
    z[i] = np.clip(-y / s, -8.0, 8.0); m[i] = True   # cap any single point at 8 sigma (both signs)
    return z, m

def octaves(pmin=PMIN, pmax=PMAX):
    out, p = [], pmin
    while p < pmax:
        out.append((p, min(2 * p, pmax))); p *= 2
    return out

def search(z, pmin=PMIN, pmax=PMAX, cad=CAD):
    ts = TimeSeries.from_numpy_array(z, tsamp=cad * 86400)
    res = []; span = len(z) * cad; cadm = cad * 1440
    for lo, hi in octaves(pmin, pmax):
        hi = min(hi, span / 3.2)
        if hi <= lo * 1.01: continue
        dmin = dmin_min(lo)
        bins = max(int(lo * 1440 / max(dmin / 2, cadm)), 8)
        bins = min(bins, int(lo * 1440 / cadm))
        if bins < 6: continue
        try:
            _, pg = ffa_search(ts, period_min=lo * 86400, period_max=hi * 86400, fpmin=3,
                               bins_min=int(bins * 0.95), bins_max=int(bins * 1.05) + 1,
                               ducy_max=0.25, wtsp=1.5, deredden=False, already_normalised=True)
        except (IndexError, ValueError):
            continue
        snr = pg.snrs.astype(np.float64); wbin = np.asarray(pg.widths)
        k = snr.argmax(axis=1); P = pg.periods / 86400.0
        res.append((P, wbin[k] * P * 1440 / pg.foldbins, snr[np.arange(len(P)), k]))
    if not res: return np.array([]), np.array([]), np.array([])
    P = np.concatenate([r[0] for r in res]); W = np.concatenate([r[1] for r in res]); S = np.concatenate([r[2] for r in res])
    o = np.argsort(P); return P[o], W[o], S[o]
