"""Exocomet (asymmetric single dip) search library.

Pipeline per sector: good cadences -> 30-min bins -> remove pulsations (iterative sinusoid
prewhitening, f > 0.5 c/d) -> two-pass running-median detrend (3 d, dips clipped in pass 2) ->
matched filter with a bank of comet templates (fast linear ingress, exponential egress) ->
single-event statistic SES = amplitude / robust scatter of all amplitudes in that sector.

sign=+1 searches dips; sign=-1 flips the light curve first (null run): everything downstream,
including clipping of upward spikes, is applied identically after the flip.
"""
import numpy as np, warnings
from scipy.ndimage import median_filter
warnings.filterwarnings('ignore')

BIN = 30 / 1440.
WIN = 3.0               # detrend window (d), >= 3x longest template
# comet template bank: (ingress tau_i, egress e-folding tau_e) in days
BANK = [(ti, te) for ti in (0.021, 0.06, 0.15) for te in (0.08, 0.16, 0.32, 0.64)]
QBITS = 1 | 2 | 4 | 8 | 32 | 128 | 1024   # pointing / desat / manual exclude etc. (bad)
DESAT = 32                                # reaction-wheel desaturation (momentum dump)
SCAT = 2048 | 4096                        # stray / scattered light flags


def template(ti, te, dt=BIN):
    """Comet profile sampled on the bin grid; t=0 at first contact; unit peak; length ~ ti+5te."""
    n = int(np.ceil((ti + 5 * te) / dt)) + 1
    t = (np.arange(n) + 0.5) * dt
    T = np.where(t < ti, t / ti, np.exp(-(t - ti) / te))
    return T


def bin_sector(t, f, q, ok=None):
    """Uniform 30-min grid (NaN where empty) from good cadences of one sector."""
    g = (q == 0) & np.isfinite(f) & np.isfinite(t)
    if ok is not None:
        g &= ok
    if g.sum() < 100:
        return None
    t0 = t[g].min(); n = int((t[g].max() - t0) / BIN) + 1
    k = ((t - t0) / BIN).astype(int); k = np.clip(k, 0, n - 1)
    sf = np.bincount(k[g], f[g], n); c = np.bincount(k[g], None, n)
    fb = np.where(c > 0, sf / np.maximum(c, 1), np.nan)
    tb = t0 + (np.arange(n) + 0.5) * BIN
    return tb, fb / np.nanmedian(fb), c


def prewhiten(tb, y, nmax=12, fmin=0.5, fmax=23.0, snr_stop=4.0):
    """Remove the strongest sinusoids (pulsations) one at a time, refitting each by least squares.
    Stops when the next peak's amplitude < snr_stop x the mean amplitude spectrum level."""
    g = np.isfinite(y)
    if g.sum() < 200:
        return y, []
    tt = tb[g]; r = y[g] - np.nanmean(y[g])
    T = tt.max() - tt.min()
    fr = np.arange(fmin, fmax, 0.2 / T)
    out = []
    from astropy.timeseries import LombScargle
    for _ in range(nmax):
        ls = LombScargle(tt, r, normalization='psd', fit_mean=False, center_data=True)
        fr, P = ls.autopower(minimum_frequency=fmin, maximum_frequency=fmax, samples_per_peak=5, method='fast')
        A = np.sqrt(np.maximum(P, 0))
        i = np.argmax(A)
        if A[i] < snr_stop * np.median(A):
            break
        f0 = fr[i]
        X = np.c_[np.sin(2 * np.pi * f0 * tt), np.cos(2 * np.pi * f0 * tt)]
        b = np.linalg.lstsq(X, r, rcond=None)[0]
        r = r - X @ b
        out.append((float(f0), float(np.hypot(*b))))
    yy = y.copy(); yy[g] = r + np.nanmean(y[g])
    return yy, out


def detrend(tb, fb, win=WIN):
    """Two-pass running median, low outliers (dips) clipped in pass 2. Returns relative flux."""
    g = np.isfinite(fb)
    if g.sum() < 50:
        return fb * np.nan
    x = np.interp(tb, tb[g], fb[g]); n = int(win / BIN) | 1
    m1 = median_filter(x, n, mode='nearest'); r = x - m1
    s = 1.4826 * np.nanmedian(np.abs(r[g]))
    y = x.copy(); bad = r < -3 * s; y[bad] = m1[bad]
    m2 = median_filter(y, n, mode='nearest')
    return fb / m2


def clip_up(y, nsig=5.0):
    """NaN out upward single-bin spikes (flares) of a dip-positive series y (y = sign*(1-f))."""
    g = np.isfinite(y)
    s = 1.4826 * np.nanmedian(np.abs(y[g] - np.nanmedian(y[g])))
    z = y.copy(); z[g & (y < -nsig * s)] = np.nan
    return z, s


def mfilter(y, T, minfrac=0.7):
    """Matched-filter amplitude A(i) of template T starting at bin i; NaN if coverage < minfrac."""
    g = np.isfinite(y).astype(float); yy = np.where(g > 0, y, 0.)
    n = len(y); m = len(T)
    if n < m + 10:
        return np.full(n, np.nan)
    num = np.correlate(yy, T, 'full')[m - 1:]   # sum_j y[i+j] T[j]
    den = np.correlate(g, T * T, 'full')[m - 1:]
    full = (T * T).sum()
    A = np.where(den >= minfrac * full, num / np.maximum(den, 1e-30), np.nan)
    A[n - m + 1:] = np.nan  # template must fit inside the sector
    return A


def robust_sd(x):
    x = x[np.isfinite(x)]
    if len(x) < 30:
        return np.nan
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def prepare(L, sign=1, prew=True):
    """Yield per-sector processed series: (sector, tb, y(dip-positive, 1-f, flipped if sign=-1), sigma_bin, freqs)."""
    t = L['time']; q = L['quality']; f = L['pdcsap_flux']; S = L['sector']
    for s in np.unique(S):
        m = S == s
        b = bin_sector(t[m], f[m], q[m])
        if b is None:
            continue
        tb, fb, c = b
        if sign < 0:
            fb = 2 - fb
        fr = []
        if prew:
            fb, fr = prewhiten(tb, fb)
        fl = detrend(tb, fb)
        y = 1 - fl
        y, sig = clip_up(y)
        yield int(s), tb, y, sig, fr


def search_series(tb, y, thr=5.0):
    """Return candidate events [(t_start, ti, te, amp, ses)] above thr; best per 1.5-d window."""
    ev = []
    for ti, te in BANK:
        T = template(ti, te)
        A = mfilter(y, T)
        sd = robust_sd(A)
        if not sd > 0:
            continue
        z = A / sd
        idx = np.where(np.isfinite(z) & (z > thr))[0]
        for i in idx:
            ev.append((tb[i] - BIN / 2, ti, te, A[i], z[i]))
    ev.sort(key=lambda e: -e[4]); keep = []
    for e in ev:
        if all(abs(e[0] - k[0]) > 1.5 for k in keep):
            keep.append(e)
    return keep


def shape_test(tb, y, t0, ti, te, sig):
    """Compare comet template vs its time-reverse vs a symmetric Gaussian of equal area, each with
    free amplitude and a grid of positions. Returns dchi2_rev (rev - comet) and dchi2_sym (sym - comet),
    in units of the per-bin white scatter sig (so they are chi2 differences if noise were white)."""
    T = template(ti, te); m = len(T)
    i0 = int(round((t0 - tb[0]) / BIN))
    lo = max(0, i0 - m - 8); hi = min(len(y), i0 + 2 * m + 8)
    yy = y[lo:hi]; g = np.isfinite(yy)
    if g.sum() < m:
        return np.nan, np.nan, np.nan
    width = (T.sum()) * BIN       # equivalent width (d)
    sdg = width / np.sqrt(2 * np.pi)
    best = {}
    for name in ('comet', 'rev', 'sym'):
        bc = np.inf
        for sh in range(-m, m + 1):
            k = i0 - lo + sh
            prof = np.zeros(len(yy))
            if name == 'sym':
                tc = (np.arange(len(yy)) - k) * BIN
                prof = np.exp(-0.5 * (tc / sdg) ** 2)
            else:
                TT = T if name == 'comet' else T[::-1]
                a, b = max(k, 0), min(k + m, len(yy))
                if b - a < m // 2:
                    continue
                prof[a:b] = TT[a - k:b - k]
            w = prof[g]; d = yy[g]
            den = (w * w).sum()
            if den <= 0:
                continue
            A = (w * d).sum() / den
            if A <= 0:
                continue
            c2 = ((d - A * w) ** 2).sum()
            bc = min(bc, c2)
        best[name] = bc
    c0 = ((yy[g]) ** 2).sum()
    return (best['rev'] - best['comet']) / sig ** 2, (best['sym'] - best['comet']) / sig ** 2, (c0 - best['comet']) / sig ** 2


def _binarr(t, x, tb, ok):
    """Mean of x in each bin of the grid tb (NaN if none)."""
    k = np.round((t - tb[0]) / BIN).astype(int)
    m = ok & np.isfinite(x) & (k >= 0) & (k < len(tb))
    s = np.bincount(k[m], x[m], len(tb)); c = np.bincount(k[m], None, len(tb))
    return np.where(c > 0, s / np.maximum(c, 1), np.nan)


def event_metrics(L, sector, tb, y, sig, t0, ti, te, amp, sign=1, crowd=1.0):
    """Data-quality numbers for one event (all NaN-safe; NaN means 'could not measure')."""
    S = L['sector'] == sector
    t = L['time'][S]; q = L['quality'][S]
    dur = ti + 3 * te
    w0, w1 = t0 - 0.3, t0 + dur + 0.3
    inw = (t >= w0) & (t <= w1)
    out = {}
    out['n_desat'] = int(((q & DESAT) > 0)[inw].sum())
    out['n_scat'] = int(((q & SCAT) > 0)[(t >= t0) & (t <= t0 + dur)].sum())
    out['n_badq'] = int(((q & QBITS) > 0)[(t >= t0) & (t <= t0 + dur)].sum())
    ine = (t >= t0) & (t <= t0 + dur)
    out['badq_frac'] = float(((q & QBITS) > 0)[ine].mean()) if ine.any() else np.nan
    out['scat_frac'] = float(((q & SCAT) > 0)[ine].mean()) if ine.any() else np.nan
    td = t[(q & DESAT) > 0]
    out['desat_dt'] = float(np.min(np.abs(td - t0))) if len(td) else 99.0
    # coverage before / after (bins with data)
    g = np.isfinite(y)
    pre = (tb >= t0 - 1) & (tb < t0); post = (tb >= t0 + dur) & (tb < t0 + dur + 1)
    out['cov_pre'] = float(g[pre].mean()) if pre.any() else 0.0
    out['cov_post'] = float(g[post].mean()) if post.any() else 0.0
    # distance to sector edge or a gap > 0.5 d (on good cadences)
    tg = np.sort(t[(q == 0) & np.isfinite(L['pdcsap_flux'][S])])
    if len(tg) > 10:
        gaps = np.where(np.diff(tg) > 0.5)[0]
        edges = np.r_[tg[0], tg[-1], tg[gaps], tg[gaps + 1]]
        dd = np.minimum(np.abs(edges - t0), np.abs(edges - (t0 + dur)))
        inside = [(tg[i] < t0 + dur) and (tg[i + 1] > t0) for i in gaps]
        out['edge_d'] = 0.0 if any(inside) else float(dd.min())
    else:
        out['edge_d'] = np.nan
    ok = (q == 0)
    ev = (tb >= t0) & (tb <= t0 + dur)
    loc = ((tb >= t0 - 1.5) & (tb < t0 - 0.2)) | ((tb > t0 + dur + 0.2) & (tb <= t0 + dur + 1.5))

    def zshift(x):
        """Shift of x during the event vs local level, in units of the sector-wide scatter of
        event-length running means (red-noise aware)."""
        xb = _binarr(t, x, tb, ok)
        k = max(int(ev.sum()), 1)
        if np.isfinite(xb).sum() < 50:
            return np.nan
        xd = xb - median_filter(np.where(np.isfinite(xb), xb, np.nanmedian(xb)), int(WIN / BIN) | 1, mode='nearest')
        a, b = xd[ev], xd[loc]
        a, b = a[np.isfinite(a)], b[np.isfinite(b)]
        if len(a) < 2 or len(b) < 10:
            return np.nan
        R = mfilter(xd, np.ones(k)) if k > 1 else xd
        sd = robust_sd(R)
        if not sd > 0:
            return np.nan
        return float(abs(np.mean(a) - np.median(b)) / sd)
    out['bkg_z'] = zshift(L['sap_bkg'][S].astype(float))
    c1 = zshift(L['mom_centr1'][S].astype(float)); c2 = zshift(L['mom_centr2'][S].astype(float))
    out['cen_z'] = np.nan if not (np.isfinite(c1) and np.isfinite(c2)) else max(c1, c2)
    # SAP flux: same steps (no prewhitening), amplitude of same template at same start
    b = bin_sector(t, L['sap_flux'][S].astype(float), q)
    if b is None:
        out['sap_ratio'] = np.nan
    else:
        tbs, fbs, _ = b
        if sign < 0:
            fbs = 2 - fbs
        ys = 1 - detrend(tbs, fbs)
        T = template(ti, te); A = mfilter(ys, T)
        i = int(round((t0 + BIN / 2 - tbs[0]) / BIN))
        aa = A[max(0, i - 1):i + 2]; aa = aa[np.isfinite(aa)]
        out['sap_ratio'] = float(np.max(aa) / crowd / amp) if len(aa) and amp > 0 else np.nan
    # flare / bump within +-1 d (upward spikes in the dip-positive series appear as negative y)
    near = (tb >= t0 - 1) & (tb <= t0 + dur + 1)
    out['bump_sig'] = float(np.nanmax(-y[near]) / sig) if np.isfinite(y[near]).any() else np.nan
    dr, ds, dn = shape_test(tb, y, t0, ti, te, sig)
    out['dchi2_rev'] = dr; out['dchi2_sym'] = ds; out['dchi2_null'] = dn
    return out
