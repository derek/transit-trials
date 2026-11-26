"""White-dwarf short-dip search (one-off for this run; the shared toolkit thread owns the general library).
Per sector: PDCSAP, QUALITY==0, normalise, 6-h running-median detrend, 4-sigma upward clip
(applied AFTER flipping in the null run, so real and null are treated alike).
Periodic: box search on unbinned 2-min data, P = 0.18-4 d, boxes 2-40 min (not shorter than a planet's minimum for that P), phase bins half the shortest box,
frequency step from the shortest box (oversampling 2). Score per frequency = best dip delta-chi2
over phase; summed over sectors (semi-coherent). Single events: SES = box depth / scatter of all
boxes of that length in that sector."""
import numpy as np, numba as nb
from scipy.ndimage import median_filter

DUR_MIN = np.array([2, 4, 6, 10, 16, 24, 40])     # box lengths in minutes
BINMIN = 1.0                                      # phase-bin width, minutes
TSPAN = 27.0                                      # grid baseline (one sector), days
OS = 2.0

PMIN, PMAX = 0.18, 4.0   # Roche limit for rocky bodies ~0.19 d (WD 1145+017 is 0.1875 d); >=6 transits/sector

def dmin_days(P):
    return max(2.0, 2.8 * P ** (1 / 3)) / 1440.0

def freq_grid(pmin=PMIN, pmax=PMAX, os=OS):
    # step: phase drift across the sector < (shortest physical box)/os; shortest box = max(2, 2.8*P^(1/3)) min
    f, fs = 1.0 / pmax, []
    while f < 1.0 / pmin:
        fs.append(f)
        dmin = dmin_days(1.0 / f)
        f += dmin * f / (os * TSPAN)
    return np.array(fs)

def prep_sector(t, f, q, flip=False, win_d=0.25, clip=4.0):
    """returns t, y (relative flux - 1, dips negative), w (1/sigma^2) or None"""
    g = (q == 0) & np.isfinite(f) & np.isfinite(t)
    t, f = t[g], f[g]
    if len(t) < 1000: return None
    f = f / np.nanmedian(f)
    if flip: f = 2.0 - f       # null run: identical pipeline on the upside-down light curve
    dt = np.median(np.diff(t)); k = int(round(win_d / dt)) | 1
    trend = median_filter(f, size=k, mode='nearest')
    y = f / trend - 1.0
    s = 1.4826 * np.median(np.abs(y - np.median(y)))
    if not np.isfinite(s) or s <= 0: return None
    keep = y < clip * s                    # upward clip only (flares, cosmic rays)
    t, y = t[keep], y[keep]
    s = 1.4826 * np.median(np.abs(y - np.median(y)))
    return t, y, np.full(len(y), 1.0 / s**2), s

@nb.njit(cache=True, fastmath=True, parallel=True)
def bls_sector(t, y, w, freqs, dur_min):
    """best dip delta-chi2 per frequency per box length (minutes); boxes shorter than the
    shortest physical box for that period are skipped (left 0). Phase bin = 1/2 shortest box."""
    nf, nd = len(freqs), len(dur_min)
    out = np.zeros((nf, nd)); ph = np.zeros((nf, nd))
    t0 = t[0]
    for i in nb.prange(nf):
        fr = freqs[i]
        P = 1.0 / fr
        dmin = max(2.0, 2.8 * P ** (1.0 / 3.0))
        binw = dmin / 2.0
        nbin = int(P * 1440.0 / binw)
        sy = np.zeros(nbin); sw = np.zeros(nbin)
        for j in range(len(t)):
            p = (t[j] - t0) * fr
            p -= np.floor(p)
            b = int(p * nbin)
            if b >= nbin: b = nbin - 1
            sy[b] += w[j] * y[j]; sw[b] += w[j]
        for di in range(nd):
            if dur_min[di] < dmin - 1e-9: continue
            k = int(round(dur_min[di] / binw))
            if k < 1: k = 1
            if k >= nbin // 4: continue
            cy = 0.0; cw = 0.0
            for b in range(k):
                cy += sy[b]; cw += sw[b]
            best = 0.0; bb = 0
            for b in range(nbin):
                if cw > 0 and cy < 0:
                    v = cy * cy / cw
                    if v > best:
                        best = v; bb = b
                cy += sy[(b + k) % nbin] - sy[b]; cw += sw[(b + k) % nbin] - sw[b]
            out[i, di] = best; ph[i, di] = (bb + 0.5 * k) / nbin
    return out, ph

@nb.njit(cache=True)
def ses_sector(t, y, w, dur_min):
    """single-event depth/sigma for every box start (box length in minutes, window by time)"""
    n = len(t); res = np.zeros(n); dep = np.zeros(n); npt = np.zeros(n, np.int64)
    L = dur_min / 1440.0
    j = 0; sy = 0.0; sw = 0.0
    for i in range(n):
        while j < n and t[j] < t[i] + L:
            sy += w[j] * y[j]; sw += w[j]; j += 1
        if sw > 0:
            dep[i] = -sy / sw; res[i] = dep[i] * np.sqrt(sw); npt[i] = j - i
        sy -= w[i] * y[i]; sw -= w[i]
    return dep, res, npt
