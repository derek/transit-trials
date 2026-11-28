"""Transit-timing measurement for the TTV search (search-specific code; not a general library).

Steps for one planet:
  load_star()      per sector, SPOC 2-min if it exists, else TESS-SPOC FFI; QUALITY==0; flux / sector median
  build_template() fold on the ephemeris, local quadratic baseline per transit, fit a trapezoid
                   (depth, total duration T14, ingress fraction) -> fixed shape
  time_transits()  for every transit: grid over mid-time, at each grid point linear least squares for
                   quadratic baseline + depth scale; chi2 curve -> best time, 1-sigma from delta-chi2 = 1
                   after scaling by reduced chi2. Coverage rules (fail-closed): >= 60% of expected in-transit
                   points, data on both ingress and egress halves, >= 10 out-of-transit points on each side.
  stats()          linear-ephemeris fit; best sinusoid + line over TTV periods 2P..2*span (delta chi2, amplitude);
                   quadratic term (delta chi2).
Exposure time is integrated (7-point supersampling) so 10- and 30-min FFI cadences are handled.
"""
import sys, numpy as np
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc

BTJD = 2457000.0


def load_star(tic):
    """Returns dict with t, f, exp (days), sector arrays; or raises lc.FetchError. Empty -> None."""
    parts = {}
    used = {}
    for src in ['spoc2min', 'tess-spoc']:
        try:
            d = lc.lightcurve(tic, src)
        except lc.FetchError:
            raise
        if d is None or len(d.sectors) == 0:
            continue
        g = d.good()
        t = np.asarray(g['time'], float); f = np.asarray(g['pdcsap_flux'], float)
        sec = np.asarray(g['sector'], int) if 'sector' in g else None
        if sec is None:
            raise RuntimeError('no sector column')
        for s in np.unique(sec):
            if s in parts:
                continue
            m = (sec == s) & np.isfinite(t) & np.isfinite(f) & (f > 0)
            if m.sum() < 100:
                continue
            ts, fs = t[m], f[m]
            o = np.argsort(ts); ts, fs = ts[o], fs[o]
            dt = np.median(np.diff(ts))
            parts[s] = (ts, fs / np.median(fs), dt)
            used[int(s)] = src
    if not parts:
        # faint TOIs found by MIT's QLP have no SPOC light curve: use QLP simple-aperture flux
        try:
            d = lc.lightcurve(tic, 'qlp')
        except lc.FetchError:
            raise
        if d is not None and len(d.sectors):
            g = d.good()
            t = np.asarray(g['time'], float); f = np.asarray(g['sap_flux'], float); sec = np.asarray(g['sector'], int)
            for s in np.unique(sec):
                m = (sec == s) & np.isfinite(t) & np.isfinite(f) & (f > 0)
                if m.sum() < 100:
                    continue
                ts, fs = t[m], f[m]
                o = np.argsort(ts); ts, fs = ts[o], fs[o]
                parts[s] = (ts, fs / np.median(fs), np.median(np.diff(ts)))
                used[int(s)] = 'qlp'
    if not parts:
        return None
    t = np.concatenate([parts[s][0] for s in sorted(parts)])
    f = np.concatenate([parts[s][1] for s in sorted(parts)])
    e = np.concatenate([np.full(len(parts[s][0]), parts[s][2]) for s in sorted(parts)])
    sc = np.concatenate([np.full(len(parts[s][0]), s) for s in sorted(parts)])
    return dict(t=t, f=f, exp=e, sector=sc, sources=used)


def trap(dt, T14, fin):
    """Unit-depth trapezoid (1 = full depth). dt = time from mid-transit (d)."""
    x = np.abs(dt)
    T12 = max(fin, 1e-3) * T14
    half = T14 / 2
    y = np.zeros_like(x)
    full = x <= half - T12
    y[full] = 1
    ing = (x > half - T12) & (x < half)
    y[ing] = (half - x[ing]) / T12
    return y


SUB = (np.arange(7) - 3) / 7.0


def trap_int(dt, T14, fin, exp):
    """Exposure-integrated trapezoid."""
    off = np.outer(exp, SUB)            # (n,7)
    return trap((dt[:, None] + off).ravel(), T14, fin).reshape(off.shape).mean(1)


def trap_int_grid(dt, shifts, T14, fin, exp):
    """Exposure-integrated unit trapezoid for many trial shifts at once: (len(shifts), len(dt))."""
    x = dt[None, :, None] - shifts[:, None, None] + (exp[:, None] * SUB[None, :])[None, :, :]
    x = np.abs(x)
    T12 = max(fin, 1e-3) * T14
    half = T14 / 2
    y = np.clip((half - x) / T12, 0, 1)
    return y.mean(2)


def epochs_in_data(t, P, T0):
    n0 = np.floor((t.min() - T0) / P) - 1; n1 = np.ceil((t.max() - T0) / P) + 1
    return np.arange(n0, n1 + 1).astype(int)


def mask_windows(t, planets, pad=1.0):
    """True where t is within (pad x duration) of any listed planet's predicted transit centre."""
    m = np.zeros(len(t), bool)
    for P, T0, dur in planets:
        ph = ((t - T0 + 0.5 * P) % P) - 0.5 * P
        m |= np.abs(ph) < pad * dur
    return m


def _window(t, tc, hw):
    i0, i1 = np.searchsorted(t, [tc - hw, tc + hw])
    return slice(i0, i1)


def coarse_times(L, P, T0, dur, other_mask=None, inject=None):
    """Stage 1: box-shaped dip scan over a wide window around each predicted transit, so large TTVs
    (TOI-216 c moves +-6 h) are followed. Returns DataFrame-like list: epoch, tc_coarse, snr."""
    t, f = L['t'], L['f']
    if inject is not None:
        f = f * inject(t)
    keep = ~other_mask if other_mask is not None else np.ones(len(t), bool)
    W = min(max(2 * dur, 0.2), 0.2 * P)
    out = []
    for n in epochs_in_data(t, P, T0):
        tc = T0 + n * P
        sl = _window(t, tc, W + 2 * dur)
        k = keep[sl]
        tt, ff = t[sl][k], f[sl][k]
        if len(tt) < 30:
            continue
        g = np.linspace(-W, W, int(2 * W / (dur / 12)) + 1)
        x = tt[None, :] - tc - g[:, None]
        ii = np.abs(x) < dur / 2
        oo = (np.abs(x) > 0.75 * dur) & (np.abs(x) < 2 * dur)
        ni, no = ii.sum(1), oo.sum(1)
        okg = (ni >= 5) & (no >= 10)
        best = (-np.inf, np.nan)
        if okg.any():
            mo = np.where(oo, ff[None, :], 0).sum(1) / np.maximum(no, 1)
            mi = np.where(ii, ff[None, :], 0).sum(1) / np.maximum(ni, 1)
            dev = np.where(oo, np.abs(ff[None, :] - mo[:, None]), np.nan)
            sg = 1.2533 * np.nanmean(dev, 1)                   # mean abs deviation -> sigma
            with np.errstate(divide='ignore', invalid='ignore'):
                snr = np.where(okg & (sg > 0), (mo - mi) / (sg / np.sqrt(np.maximum(ni, 1))), -np.inf)
            j = int(np.argmax(snr))
            if np.isfinite(snr[j]):
                best = (float(snr[j]), tc + g[j])
        if np.isfinite(best[0]):
            out.append((int(n), best[1], best[0]))
    return out


def predictions(L, P, T0, dur, other_mask=None, inject=None, snr_min=7.0):
    """Per-epoch predicted centre for fine timing: the coarse time where the coarse dip is clear
    (SNR >= snr_min), else the linear ephemeris refit from the clear ones."""
    ct = coarse_times(L, P, T0, dur, other_mask, inject)
    if not ct:
        return {}, (P, T0), ct
    n = np.array([c[0] for c in ct]); tc = np.array([c[1] for c in ct]); sn = np.array([c[2] for c in ct])
    g = sn >= snr_min
    if g.sum() >= 3:
        p = np.polyfit(n[g], tc[g], 1); P1, T01 = p[0], p[1]
    else:
        P1, T01 = P, T0
    pred = {int(nn): (tt if ss >= snr_min else T01 + P1 * nn) for nn, tt, ss in zip(n, tc, sn)}
    return pred, (P1, T01), ct


def build_template(L, P, T0, dur, other_mask=None, depth0=1e-3, pred=None, inject=None):
    """Fit trapezoid shape (and small T0 shift) to the folded, locally detrended transits.
    pred: optional {epoch: centre} used to align transits before folding (shape only)."""
    from scipy.optimize import least_squares
    t, f, ex = L['t'], L['f'], L['exp']
    if inject is not None:
        f = f * inject(t)
    keep = ~other_mask if other_mask is not None else np.ones(len(t), bool)
    hw = 1.5 * dur
    X, Y, E = [], [], []
    for n in epochs_in_data(t, P, T0):
        tc = T0 + n * P
        if pred is not None:
            if int(n) not in pred:
                continue
            tc = pred[int(n)]
        sl = _window(t, tc, hw)
        tt, ff, ee = t[sl], f[sl], ex[sl]
        k = keep[sl]
        tt, ff, ee = tt[k], ff[k], ee[k]
        if len(tt) < 20:
            continue
        dt = tt - tc
        oot = np.abs(dt) > 0.75 * dur
        if (oot & (dt < 0)).sum() < 10 or (oot & (dt > 0)).sum() < 10 or (~oot).sum() < 10:
            continue
        c = np.polyfit(dt[oot], ff[oot], 2)
        X.append(dt); Y.append(ff / np.polyval(c, dt) - 1); E.append(ee)
    if not X:
        return None
    X = np.concatenate(X); Y = np.concatenate(Y); E = np.concatenate(E)
    sig = 1.4826 * np.median(np.abs(Y[np.abs(X) > 0.75 * dur] - np.median(Y[np.abs(X) > 0.75 * dur])))
    good = np.abs(Y) < 10 * sig + 3 * depth0
    X, Y, E = X[good], Y[good], E[good]

    def res(p):
        dep, T14, fin, sh = p
        return (Y + dep * trap_int(X - sh, T14, fin, E)) / sig
    p0 = [max(depth0, 3 * sig / np.sqrt(len(Y))), dur, 0.15, 0.0]
    r = least_squares(res, p0, bounds=([0, 0.3 * dur, 0.01, -0.3 * dur], [0.9, 2.5 * dur, 0.5, 0.3 * dur]))
    dep, T14, fin, sh = r.x
    chi2r = np.sum(r.fun ** 2) / (len(Y) - 4)
    return dict(depth=dep, T14=T14, fin=fin, shift=sh, sig=sig, chi2r=chi2r, npts=len(Y))


def time_one(tt, ff, ee, tc_pred, tpl, search):
    """Time one transit. Returns (tc, err, depth_scale, info) or (nan, nan, nan, reason)."""
    T14, fin, dep = tpl['T14'], tpl['fin'], tpl['depth']
    dt = tt - tc_pred
    # coverage (fail-closed)
    intr = np.abs(dt) < T14 / 2
    cad = np.median(ee)
    n_exp = T14 / max(np.median(np.diff(tt)) if len(tt) > 1 else cad, 1e-4)
    if intr.sum() < 0.6 * n_exp:
        return np.nan, np.nan, np.nan, 'coverage_in'
    if (intr & (dt < 0)).sum() < 0.2 * n_exp or (intr & (dt > 0)).sum() < 0.2 * n_exp:
        return np.nan, np.nan, np.nan, 'coverage_halves'
    oot = np.abs(dt) > T14 / 2 + search
    if (oot & (dt < 0)).sum() < 10 or (oot & (dt > 0)).sum() < 10:
        return np.nan, np.nan, np.nan, 'coverage_oot'
    # outlier clip on OOT scatter
    c = np.polyfit(dt[oot], ff[oot], 2)
    r0 = ff - np.polyval(c, dt)
    s0 = 1.4826 * np.median(np.abs(r0[oot] - np.median(r0[oot])))
    if not np.isfinite(s0) or s0 <= 0:
        return np.nan, np.nan, np.nan, 'bad_scatter'
    ok = (r0 < 6 * s0 + 2 * dep) & (r0 > -6 * s0 - 2 * dep)
    tt, ff, ee, dt = tt[ok], ff[ok], ee[ok], dt[ok]
    grid = np.linspace(-search, search, 161)
    A0 = np.vstack([np.ones_like(dt), dt, dt ** 2]).T
    Q, _ = np.linalg.qr(A0)
    fp = ff - Q @ (Q.T @ ff)                                  # flux with the quadratic baseline projected out
    M = trap_int_grid(dt, grid, T14, fin, ee)                  # (ngrid, npts) unit-depth models
    Mp = M - (M @ Q) @ Q.T
    mm = np.einsum('ij,ij->i', Mp, Mp); mf = Mp @ fp
    with np.errstate(divide='ignore', invalid='ignore'):
        amp = np.where(mm > 0, -mf / mm, 0.0)                  # model is baseline - amp*m  => amp = -(m.f)/(m.m)
        chi = fp @ fp - np.where(mm > 0, mf ** 2 / mm, 0.0)
    j = int(np.argmin(chi))
    if j == 0 or j == len(grid) - 1:
        return np.nan, np.nan, np.nan, 'edge_of_search'
    nfree = len(ff) - 5
    s2 = chi[j] / nfree
    chi_n = chi / s2
    # parabola refine around minimum
    jj = slice(max(j - 3, 0), min(j + 4, len(grid)))
    a, b, c2 = np.polyfit(grid[jj], chi_n[jj], 2)
    if a <= 0:
        return np.nan, np.nan, np.nan, 'flat_chi2'
    best = -b / (2 * a)
    # error: delta chi2 = 1 from full curve (robust to non-parabolic)
    lev = chi_n.min() + 1
    below = np.where(chi_n <= lev)[0]
    err_curve = max(grid[below.max()] - grid[below.min()], grid[1] - grid[0]) / 2
    err_par = 1 / np.sqrt(a)
    err = max(err_curve, err_par)
    scale = amp[j] / dep if dep > 0 else np.nan
    if not (scale > 0.3):
        return np.nan, np.nan, np.nan, 'no_dip'
    return tc_pred + best, err, scale, 'ok'


def time_transits(L, P, T0, tpl, other_mask=None, inject=None, search=None, pred=None):
    """Measure every transit. inject: function(t)->flux factor multiplied into f (for fakes).
    Returns structured list of dicts."""
    t, f, ex = L['t'], L['f'], L['exp']
    if inject is not None:
        f = f * inject(t)
    keep = ~other_mask if other_mask is not None else np.ones(len(t), bool)
    T14 = tpl['T14']
    if search is None:
        search = max(0.5 * T14, 30 / 1440)
    hw = T14 / 2 + search + max(1.0 * T14, 0.1)
    out = []
    for n in epochs_in_data(t, P, T0):
        tc = T0 + n * P
        if pred is not None:
            if int(n) not in pred:
                continue
            tc = pred[int(n)]
        sl = _window(t, tc, hw)
        k = keep[sl]
        tt, ff, ee = t[sl][k], f[sl][k], ex[sl][k]
        if len(tt) < 30:
            continue
        r = time_one(tt, ff, ee, tc, tpl, search)
        sec = int(np.median(L['sector'][sl])) if (sl.stop - sl.start) > 0 else -1
        out.append(dict(epoch=int(n), tc_pred=tc, tc=r[0], err=r[1], scale=r[2], status=r[3], sector=sec,
                        cad_min=float(np.median(ee) * 1440)))
    return out


def linfit(n, t, e):
    w = 1 / e ** 2
    A = np.vstack([np.ones_like(n, dtype=float), n]).T
    W = A * w[:, None]
    cov = np.linalg.inv(A.T @ W)
    p = cov @ (W.T @ t)
    r = t - A @ p
    return p, cov, r, float(np.sum(r ** 2 * w))


def stats(n, t, e, P, span):
    """Linear, quadratic and sinusoid+linear fits to transit times. e in days."""
    n = np.asarray(n, float); t = np.asarray(t, float); e = np.asarray(e, float)
    # outlier rule (same for real and fake series): drop transits whose error is > 5x the median,
    # then up to 3 passes dropping single points > 5 robust sigma from the straight line.
    # A smooth wobble (even +-6 h) has no such outliers: its residuals have MAD ~ amplitude.
    n_in = len(n)
    k = e <= 5 * np.median(e) if len(e) else np.ones(0, bool)
    n, t, e = n[k], t[k], e[k]
    for _ in range(3):
        if len(n) < 8:
            break
        _, _, r0, _ = linfit(n, t, e)
        z = r0 / e
        sz = 1.4826 * np.median(np.abs(z - np.median(z)))
        bad = np.abs(z - np.median(z)) > 5 * max(sz, 1.0)
        if not bad.any():
            break
        n, t, e = n[~bad], t[~bad], e[~bad]
    N = len(n)
    out = dict(N=N, n_clipped=int(n_in - N))
    if N < 8:
        out.update(status='too_few'); return out
    p, cov, r, chi_lin = linfit(n, t, e)
    out.update(T0=p[0], P=p[1], chi2_lin=chi_lin, dof_lin=N - 2, chi2r_lin=chi_lin / (N - 2),
               rms_min=float(np.sqrt(np.mean(r ** 2)) * 1440), med_err_min=float(np.median(e) * 1440))
    w = 1 / e ** 2
    # quadratic
    A = np.vstack([np.ones(N), n, n ** 2]).T
    cq = np.linalg.lstsq(A * np.sqrt(w)[:, None], r * np.sqrt(w), rcond=None)[0]
    chi_q = float(np.sum((r - A @ cq) ** 2 * w))
    out.update(dchi2_quad=chi_lin - chi_q, quad_coef_min=float(cq[2] * 1440))
    # sinusoid + line over TTV periods (in days) 2P .. 2*span
    tt = p[0] + p[1] * n
    pmin, pmax = 2.05 * P, max(2 * span, 4 * P)
    fmax, fmin = 1 / pmin, 1 / pmax
    nf = int(min(5000, max(200, 5 * span * (fmax - fmin))))
    freqs = np.linspace(fmin, fmax, nf)
    ph = 2 * np.pi * freqs[:, None] * tt[None, :]
    S, C = np.sin(ph), np.cos(ph)
    # fit line + sinusoid to the residuals of the linear ephemeris (well conditioned), n centred and scaled
    nc = (n - n.mean()) / max(n.std(), 1)
    one = np.ones_like(S); nn = np.broadcast_to(nc, S.shape)
    A = np.stack([one, nn, S, C], axis=2)                      # (nf, N, 4)
    Aw = A * w[None, :, None]
    ATA = np.einsum('fni,fnj->fij', Aw, A)
    ATy = np.einsum('fni,n->fi', Aw, r)
    c_all = np.linalg.solve(ATA, ATy[..., None])[..., 0]
    resid = r[None, :] - np.einsum('fni,fi->fn', A, c_all)
    chs = np.sum(resid ** 2 * w[None, :], 1)
    j = int(np.argmin(chs))
    ch, fr, c = float(chs[j]), freqs[j], c_all[j]
    out.update(dchi2_sin=chi_lin - ch, ttv_period_d=1 / fr, ttv_amp_min=float(np.hypot(c[2], c[3]) * 1440),
               status='ok')
    return out
