"""FFA (riptide) periodic dip search on one sector, octave by octave so the phase-bin width
never exceeds half... the shortest physical box at that period (dmin(P) = max(2, 2.8 P^(1/3)) min)."""
import numpy as np
from riptide import TimeSeries, ffa_search
CAD = 2.0 / 1440.0

def uniform(t, y, s):
    """put a sector on a uniform 2-min grid; gaps = 0; returns z (dips positive), mask"""
    i = np.round((t - t[0]) / CAD).astype(int)
    z = np.zeros(i.max() + 1, np.float32); m = np.zeros(i.max() + 1, bool)
    z[i] = np.clip(-y / s, -8.0, 8.0); m[i] = True   # cap any single point at 8 sigma (both signs, real and flip alike)
    return z, m

def octaves(pmin=0.18, pmax=4.0):
    out, p = [], pmin
    while p < pmax:
        out.append((p, min(2 * p, pmax))); p *= 2
    return out

def search(z, pmin=0.18, pmax=4.0):
    """returns list of arrays (period_d, width_min, snr) best width per period, for each octave"""
    ts = TimeSeries.from_numpy_array(z, tsamp=CAD * 86400)
    res = []
    span = len(z) * CAD
    for lo, hi in octaves(pmin, pmax):
        hi = min(hi, span / 3.2)              # need >= 3 periods in the data (fpmin), with margin
        if hi <= lo * 1.01: continue
        dmin = max(2.0, 2.8 * lo ** (1 / 3))
        bins = max(int(lo * 1440 / max(dmin / 2, 2.0)), 16)
        bins = min(bins, int(lo * 1440 / 2.0))       # can't be finer than native 2 min
        _, pg = ffa_search(ts, period_min=lo * 86400, period_max=hi * 86400, fpmin=3,
                           bins_min=int(bins * 0.95), bins_max=int(bins * 1.05) + 1,
                           ducy_max=0.05, wtsp=1.5, deredden=False, already_normalised=True)
        snr = pg.snrs.astype(np.float64)               # (nper, nwidth)
        wbin = np.asarray(pg.widths)
        k = snr.argmax(axis=1)
        P = pg.periods / 86400.0
        res.append((P, wbin[k] * P * 1440 / pg.foldbins, snr[np.arange(len(P)), k]))
    if not res: return np.array([]), np.array([]), np.array([])
    P = np.concatenate([r[0] for r in res]); W = np.concatenate([r[1] for r in res]); S = np.concatenate([r[2] for r in res])
    o = np.argsort(P)
    return P[o], W[o], S[o]
