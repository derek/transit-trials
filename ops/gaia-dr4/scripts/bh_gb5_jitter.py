"""DRAFT GB5 v1.1 input step (not in force until Derek approves the addendum; see
blackholes/prereg_bh_v1_gb5_addendum_DRAFT.md).

Why: frozen GB5 v1 adds Gaia's single-star AGIS excess noise to every CCD error. In DR4 that number is
inflated by the very orbit we fit (BH1 1.13 mas, BH2 1.95, BH3 6.58 vs ~0.1 mas CCD errors), so the
orbit fit's chi2/dof is << 1, the error bars are 10-50x too big and BH1-3 all fail GB5.

v1.1: per-transit error = combined CCD centroid error (no AGIS excess noise) plus a per-transit jitter s
(added in quadrature), with s chosen so that the best orbit fit has chi2/dof = 1 (s = 0 if it is already <= 1).
s is found with (P, e, tp) held at the s=0 best fit and the linear part refit at each trial s; then the
frozen bh_gb5.refit runs unchanged on the result (shuffle null, jackknife, fM bound all as v1).
"""
import numpy as np
import bh_gb5 as G5


def transits_no_excess(rows):
    rows0 = [dict(r, agis_source_excess_noise=0.0) for r in rows]
    return G5.transits_from_epoch_astrometry(rows0)


def fit_jitter(d0, n_starts=20, seed=20261202, tol=1e-4):
    best = G5.fit_orbit(d0, n_starts=n_starts, seed=seed)
    t_ref = float(np.mean(d0['t'])); dof = max(len(d0['t']) - 12, 1)
    P, e = best['period'], best['e']
    # recover tp from the frozen fit: refit phase on a grid at fixed P, e (lin part solved exactly)
    phs = np.linspace(0, P, 721)[:-1]
    chis = [G5.lin_fit(d0, P, e, tp, t_ref)[0] for tp in phs]
    tp = phs[int(np.argmin(chis))]

    def red(s):
        d = dict(d0); d['sig'] = np.sqrt(d0['sig'] ** 2 + s * s)
        return G5.lin_fit(d, P, e, tp, t_ref)[0] / dof

    if red(0.0) <= 1.0:
        return 0.0, best
    lo, hi = 0.0, 1.0
    while red(hi) > 1.0:
        hi *= 2
        if hi > 1e3:
            break
    while hi - lo > tol * max(hi, 1e-3):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if red(mid) > 1.0 else (lo, mid)
    return 0.5 * (lo + hi), best


def transits_v11(rows, **kw):
    d0 = transits_no_excess(rows)
    s, _ = fit_jitter(d0, **kw)
    d = dict(d0); d['sig'] = np.sqrt(d0['sig'] ** 2 + s * s)
    return d, s
