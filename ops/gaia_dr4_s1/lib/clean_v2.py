"""Search 1 v2 light-curve cleaning (addendum 5 Dec 2026, docs/gaia_dr4_s1/prereg_s1_v2_addendum.yaml).

Why: in the first run (v1) `gaiats.prepare` dropped only points brighter than 5 sigma. Upside-down, those very points
become dips, so the upside-down copy of a star kept stray points that the real copy had lost (or the reverse for
dips), and one star set the null cutoff at SNR 1300. v2 clips stray points on BOTH sides, once, BEFORE the light
curve is turned upside down, so the real and upside-down copies hold exactly the same points.
"""
import numpy as np

CLIP = 10.0         # sigma, robust scatter, both sides. 5 would also clip genuine deep dips (a 6% dip at 1% scatter); 10 only stray points
WIN = 30.0          # days, running-median detrend (same as v1)


def prepare_v2(t, f, e, win=WIN, clip=CLIP, invert=False):
    """Returns t, y, s, infl, n_clipped. Same detrend and error inflation as gaiats.prepare; the only change is the
    clip: |y| >= clip * s (after inflation) is dropped, whatever the sign, and the flip happens after the clip."""
    o = np.argsort(t); t, f, e = t[o], f[o], e[o]
    y = f / np.median(f) - 1.0; s = e / np.median(f)
    tr = np.array([np.median(y[np.abs(t - ti) < win]) for ti in t])
    y = y - tr
    r = y / s
    mad = 1.4826 * np.median(np.abs(r - np.median(r)))
    infl = max(1.0, mad) if np.isfinite(mad) else np.nan
    s = s * infl
    keep = np.abs(y) < clip * s
    t, y, s = t[keep], y[keep], s[keep]
    if invert:
        y = -y
    return t, y, s, infl, int((~keep).sum())


def inject_box(t, f, P, T0, dur, depth):
    """Multiply the flux by (1 - depth) inside a box transit of length dur (days) repeating every P days."""
    ph = ((t - T0 + P / 2) % P) - P / 2
    return np.where(np.abs(ph) < dur / 2, f * (1.0 - depth), f)


def harmonic_hit(P_found, P_true, tol=0.002):
    """True if a found period equals the true one, or half or double it, within 0.2% (same rule as scripts/inject.py)."""
    return any(abs(P_found / P_true * m - 1) < tol for m in (1.0, 2.0, 0.5))
