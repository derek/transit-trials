"""Search a light curve for repeating box-shaped dips (BLS), and the upside-down null.

In plain words: fold the light curve at many trial periods and look for a dip that repeats.
Two scores are computed and the stronger one is kept:
- semi-coherent: each observing season is folded on its own and the seasons' scores are added.
  Tolerant of small period errors, good for stars watched for long continuous stretches;
- coherent: all data folded together on a fine period grid, over the whole period range. Needed for
  stars seen only one or two sectors per season, where a 15-40 day planet gives <= 2 transits per season
  and the semi-coherent score loses it (the main cause of run 2's 12-of-24 recovery), and for stars
  with unequal seasons, where the short seasons add noise but little signal (TOI-7709.01).
Each score spectrum is turned into an SDE (how far a peak stands above the spectrum's own running
median, in robust standard deviations). Unlike run 2 (srch3.sde), no fixed number of grid points is
blanked at the long-period end, which had made periods above ~28 d invisible on short-baseline stars.
Up to 6 peaks per mode (12 per star) are kept, harmonics excluded, and after a strong detection its transits are
masked and the search is repeated so a second planet is not hidden by the first.

    from transit import data, periodic
    L = data.load(tic); st = data.star(tic)
    res = periodic.search(L, st)             # dict with 'peaks': [{P, t0, dur, depth, sde, mode, iter}]
    null = periodic.search(L, st, invert=True)   # same search on the flipped light curve
"""
import math
import numpy as np
from numba import njit, prange
from scipy.ndimage import median_filter

from . import data as _data

SEASON_GAP = 60.0        # days without data that separate observing seasons
HARMONICS = tuple(sorted({a / b for a in range(1, 6) for b in range(1, 6)}))   # n/m <= 5: aliases of one signal
KD = np.array([2, 4, 6, 9])          # trial durations in phase bins of D0/6: 0.33-1.5 x D0(P)


def ref_duration(star):
    """Typical transit duration (days) at P = 10 d for this star: 0.85 x the central-transit duration
    from the star's density, falling back to run 1/3 values (M dwarfs 0.065 d, K dwarfs 0.13 d)."""
    R, M = _num(star.get('rad')), _num(star.get('mass'))
    if not (M == M and M > 0):
        M = R
    if R == R and R > 0 and M == M and M > 0:
        rho = M / R ** 3
        return 0.85 * 13.0 / 24 * (10 / 365.25) ** (1 / 3) * rho ** (-1 / 3)
    T = _num(star.get('teff'))
    return 0.065 if T == T and T < 3900 else 0.13


def _num(x):
    try:
        return float(x) if x is not None else math.nan
    except (TypeError, ValueError):
        return math.nan


def binlc(t, f, b):
    k = np.floor((t - t[0]) / b).astype(np.int64)
    u, inv, c = np.unique(k, return_inverse=True, return_counts=True)
    return np.bincount(inv, t) / c, np.bincount(inv, f) / c, c


def detrend(t, f, win, cad):
    """Two-pass running median per data segment; pass 2 ignores points > 3 sigma from pass 1."""
    out = np.full_like(f, np.nan)
    br = np.where(np.diff(t) > 0.3)[0]
    n = int(win / cad) | 1
    for seg in np.split(np.arange(len(t)), br + 1):
        if len(seg) < n // 2:
            continue
        m1 = median_filter(f[seg], size=n, mode='nearest')
        r = f[seg] - m1
        s = 1.4826 * np.median(np.abs(r))
        x = f[seg].copy(); bad = np.abs(r) > 3 * s; x[bad] = m1[bad]
        out[seg] = f[seg] / median_filter(x, size=n, mode='nearest')
    return out


def prep(L, invert=False, bin_min=15.0, win=None, star=None):
    """Good cadences -> 15-min bins -> detrended -> clipped (flares up, wild points down).
    For the null, the flux is flipped FIRST, so clipping treats both runs the same way."""
    g = _data.good(L)
    if g.sum() < 100:
        raise _data.Unavailable('fewer than 100 good cadences')
    t, f = L['t'][g], L['f'][g].astype(float)
    if invert:
        f = 2.0 - f
    if win is None:
        win = max(0.5, 5 * ref_duration(star or {}) * 1.6)   # >= ~5x the longest trial duration at 10 d
    b = bin_min / 1440.
    tb, fb, _ = binlc(t, f, b)
    fl = detrend(tb, fb, win, b)
    ok = np.isfinite(fl)
    tb, fl = tb[ok], fl[ok]
    if len(tb) < 100:
        raise _data.Unavailable('too little data after detrending')
    sd = 1.4826 * np.median(np.abs(fl - np.median(fl)))
    keep = (fl < 1 + 4 * sd) & (fl > 1 - 20 * sd)
    return tb[keep], fl[keep], float(sd), dict(win=win, bin_min=bin_min, invert=invert)


@njit(cache=True, fastmath=True, parallel=True)
def _bls(t, y, P, KD, DB0, tref):
    """Box search: for each period, the best (sum in box)^2 / count over phases and durations."""
    nP = len(P)
    best = np.zeros(nP); bt0 = np.zeros(nP); bk = np.zeros(nP, np.int64); bdep = np.zeros(nP)
    for ip in prange(nP):
        p = P[ip]
        DB = DB0 * (p / 10.0) ** (1 / 3.)
        nb = int(p / DB) + 1
        S = np.zeros(nb); C = np.zeros(nb)
        ip_ = 1.0 / p
        for i in range(len(t)):
            x = (t[i] - tref) * ip_
            b = int((x - np.floor(x)) * nb)
            if b >= nb:
                b = nb - 1
            S[b] += y[i]; C[b] += 1
        for kk in range(len(KD)):
            k = KD[kk]
            s = 0.0; c = 0.0
            for j in range(k):
                s += S[j % nb]; c += C[j % nb]
            for j in range(nb):
                if c >= 3 and s > 0:
                    v = s * s / c
                    if v > best[ip]:
                        best[ip] = v; bt0[ip] = tref + (j + k / 2.0) / nb * p; bk[ip] = k; bdep[ip] = s / c
                jj = (j + k) % nb
                s += S[jj] - S[j]; c += C[jj] - C[j]
    return best, bt0, bk, bdep


def grid(baseline, D0, pmin, pmax, os_=1.5):
    """Trial periods: step so the phase drifts by < 1/os of a duration over the baseline."""
    P = [pmin]
    while P[-1] < pmax:
        D = D0 * (P[-1] / 10) ** (1 / 3) * 0.5
        P.append(P[-1] * (1 + D / (os_ * baseline)))
    return np.array(P)


def seasons(t, gap=SEASON_GAP):
    return np.split(np.arange(len(t)), np.where(np.diff(t) > gap)[0] + 1)


def _pad_linear(x, n):
    """Extend both ends by n points along a robust straight line through the last n points (medians of
    each half, so a peak at the very end does not tilt it). A running median near the ends then follows
    the trend instead of flattening, which made fake peaks at the edges."""
    def line(seg):
        h = len(seg) // 2
        m0, m1 = np.median(seg[:h]), np.median(seg[h:])
        slope = (m1 - m0) / max(h, 1)
        return m0 - slope * (h / 2 - 0.5), slope          # value at index 0, per-point slope
    a0, s0 = line(x[:n]); a1, s1 = line(x[-n:])
    left = a0 + s0 * np.arange(-n, 0)
    right = a1 + s1 * np.arange(n, 2 * n)
    return np.concatenate([left, x, right])


def sde(power, frac=0.02, wmax=2001):
    """Peak strength in robust sigmas above a running median. The window is a fixed FRACTION of the
    spectrum (capped); the ends are extended linearly, so no part of the period range is blanked
    (run 2's srch3.sde blanked the last 300 points: blind above ~28 d on short-baseline stars)."""
    n = len(power)
    if n < 200:
        return np.zeros(n)
    w = int(min(wmax, max(51, frac * n))) | 1
    h = w // 2
    pp = _pad_linear(power, h)
    m = median_filter(pp, size=w, mode='nearest')[h:-h]
    r = power - m
    rp = _pad_linear(np.abs(r), h)
    s = 1.4826 * median_filter(rp, size=w, mode='nearest')[h:-h]
    floor = 0.5 * np.median(s[s > 0]) if (s > 0).any() else 1.0   # a locally flat spectrum can't give infinite SDE
    return np.nan_to_num(r / np.maximum(s, floor))


def coherent_pmin(t, pmin):
    """Shortest period the coherent (all data folded together) score is computed for: the whole range.
    Until 26 Nov it started at a third of the MEDIAN season length, on the idea that the per-season score
    covers shorter periods. It does not when the seasons are unequal: TOI-7709.01 (20.92 d; seasons of 352,
    26 and 78 days, so coherent started at 26 d) scored 4 per season but 16 with all data together, because
    each season adds its own best noise bump to the per-season score while the dip only adds up coherently."""
    return pmin


def _spectra(t, f, sd, D0, pmin, pmax):
    y = 1.0 - f
    DB0 = D0 / 6.0
    out = []
    idx = [i for i in seasons(t) if len(i) > 200]
    if idx:
        Bs = max(t[i[-1]] - t[i[0]] for i in idx)
        P = grid(max(Bs, 27.0), D0, pmin, pmax)
        tot = np.zeros(len(P)); t0 = None; k = None; dep = None; bestseason = np.full(len(P), -1.0)
        for i in idx:
            b, bt, bk, bd = _bls(t[i], y[i], P, KD, DB0, t[0])
            tot += b / sd ** 2
            better = b > bestseason
            if t0 is None:
                t0, k, dep = bt.copy(), bk.copy(), bd.copy()
            else:
                t0[better], k[better], dep[better] = bt[better], bk[better], bd[better]
            bestseason = np.maximum(bestseason, b)
        out.append(('semi', P, tot, t0, k, dep))
    # coherent: all data folded together, over the whole period range (see coherent_pmin)
    Pc = coherent_pmin(t, pmin)
    B = t[-1] - t[0]
    if Pc < pmax and len(seasons(t)) > 1:
        P = grid(B, D0, Pc, pmax)
        b, bt, bk, bd = _bls(t, y, P, KD, DB0, t[0])
        out.append(('coherent', P, b / sd ** 2, bt, bk, bd))
    return out


def _is_harmonic(P, Q, tol=0.002):
    return any(abs(P / (Q * h) - 1) < tol for h in HARMONICS)


def _peaks(specs, D0, n):
    """Top peaks of EACH spectrum separately (each mode has its own null cutoff, so their SDEs are
    not compared with each other), harmonics of a stronger peak in the same mode excluded."""
    cands = []
    for mode, P, pw, t0, k, dep in specs:
        z = sde(pw)
        order = np.argsort(-z)
        taken = []
        for j in order[:5000]:
            if len(taken) >= n:
                break
            if any(_is_harmonic(P[j], P[i]) for i in taken):
                continue
            taken.append(j)
            step = P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]
            cands.append(dict(P=float(P[j]), t0=float(t0[j]), dur=float(k[j] * D0 / 6 * (P[j] / 10) ** (1 / 3)),
                              depth=float(dep[j]), sde=float(z[j]), power=float(pw[j]), mode=mode, dP=float(step)))
    return cands


def mask_transits(t, P, t0, dur, width=1.0):
    ph = ((t - t0) / P + 0.5) % 1 - 0.5
    return np.abs(ph * P) > width * dur


def search(L, star=None, invert=False, pmin=0.5, pmax=100.0, npeaks=6, mask_above=None, max_iter=3,
           prepped=None):
    """Run the search; up to `npeaks` peaks per mode (semi, coherent). `mask_above`: {mode: SDE cutoff};
    after a peak above its mode's cutoff, mask it and search again (up to max_iter passes)."""
    star = star or {}
    t, f, sd, info = prepped if prepped is not None else prep(L, invert=invert, star=star)
    D0 = ref_duration(star)
    pmax = min(pmax, (t[-1] - t[0]) / 1.5)
    peaks = []
    masked = []
    for it in range(max_iter):
        specs = _spectra(t, f, sd, D0, pmin, pmax)
        pk = _peaks(specs, D0, npeaks if it == 0 else 3)
        for p in pk:
            p['iter'] = it
            p['masked'] = list(masked)          # signals masked before this pass (vet masks them too)
            if not any(p['mode'] == q['mode'] and _is_harmonic(p['P'], q['P']) for q in peaks):
                peaks.append(p)
        if not pk or not mask_above:
            break
        above = [p for p in pk if p['sde'] > mask_above.get(p['mode'], np.inf)]
        if not above:
            break
        top = max(above, key=lambda p: p['sde'] / mask_above[p['mode']])
        m = mask_transits(t, top['P'], top['t0'], top['dur'])
        t, f = t[m], f[m]
        masked.append((top['P'], top['t0'], top['dur']))
    peaks.sort(key=lambda c: -c['sde'])
    return dict(n=int(len(t)), sd=sd, D0=D0, invert=invert, pmax=float(pmax), peaks=peaks,
                **{k: v for k, v in info.items() if k != 'invert'})
