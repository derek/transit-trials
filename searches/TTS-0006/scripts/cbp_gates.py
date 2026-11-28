"""Cheap event-level gates for the circumbinary hunt (fail-closed; missing input -> 'unmeasured').

Each gate returns (outcome, value). Outcomes: 'pass', 'fail', 'unmeasured'.
Order (cheapest first):
  E1 near_gap    box edge >= 0.25 d from any >= 3 h gap (sector ends, downlinks, eclipse masks)
  E2 common      same box in the other sample stars on the same camera: < 3 of them dip at > 5 sigma
  E3 binphase    the star's own residuals folded on the binary period show no dip at this phase
                 (< 3 sigma or < 30% of the event depth): rules out eclipse leftovers
  E4 sap         the dip is in the raw (SAP) flux too: SAP/PDC depth 0.5-2
  E5 background  no background excursion in the box (|z| < 5)
  E6 centroid    no flux-weighted centroid shift in the box (z < 5)
  E7 ses         SES above the cutoff set by the upside-down null run after E1-E6
"""
import numpy as np

CUT = dict(edge_d=0.25, cm_sigma=5.0, cm_nmax=3, binphase_sigma=3.0, binphase_frac=0.3,
           sap_lo=0.5, sap_hi=2.0, bkg_z=5.0, cen_z=5.0)


def _finite(*x):
    return all(v is not None and np.isfinite(v) for v in x)


def g_near_gap(edge_d):
    if not _finite(edge_d): return 'unmeasured', edge_d
    return ('pass' if edge_d >= CUT['edge_d'] else 'fail'), edge_d


def box_stats(B, tc, h, col='r'):
    """mean of column in the box, and white+red noise estimate from same-length boxes in the sector."""
    w = np.abs(B.t.values - tc) < h / 48.
    if w.sum() < 0.7 * h * 2: return np.nan, np.nan, int(w.sum())
    return float(np.nanmean(B[col].values[w])), np.nan, int(w.sum())


def local_z(B, tc, h, col, win=1.5):
    """z-score of the box mean of `col` relative to same-length boxes within +-win days."""
    t = B.t.values; y = B[col].values
    near = (np.abs(t - tc) < win) & np.isfinite(y)
    inbox = np.abs(t - tc) < h / 48.
    if inbox.sum() < 0.7 * h * 2 or (near & ~inbox).sum() < 3 * inbox.sum(): return np.nan
    tt = t[near & ~inbox]; yy = y[near & ~inbox]
    nb = max(int(round(h * 2)), 1)
    ref = np.array([yy[i:i + nb].mean() for i in range(0, len(yy) - nb + 1)])
    if len(ref) < 5: return np.nan
    s = np.std(ref)
    if not s > 0: return np.nan
    return float((np.nanmean(y[inbox]) - np.median(ref)) / s)


def g_common(ses_others):
    """ses_others: array of SES of the same box in other stars (NaN where not observed)."""
    v = np.asarray(ses_others, float); v = v[np.isfinite(v)]
    if len(v) < 10: return 'unmeasured', np.nan
    n = int(np.sum(v > CUT['cm_sigma']))
    return ('pass' if n < CUT['cm_nmax'] else 'fail'), n


def g_binphase(fold_depth, fold_err, event_depth):
    if not _finite(fold_depth, fold_err, event_depth) or fold_err <= 0: return 'unmeasured', np.nan
    z = fold_depth / fold_err
    bad = (z > CUT['binphase_sigma']) and (fold_depth > CUT['binphase_frac'] * event_depth)
    return ('fail' if bad else 'pass'), z


def g_sap(sap_depth, pdc_depth):
    if not _finite(sap_depth, pdc_depth) or pdc_depth <= 0: return 'unmeasured', np.nan
    r = sap_depth / pdc_depth
    return ('pass' if CUT['sap_lo'] <= r <= CUT['sap_hi'] else 'fail'), r


def g_bkg(z):
    if not _finite(z): return 'unmeasured', z
    return ('pass' if abs(z) < CUT['bkg_z'] else 'fail'), z


def g_centroid(z):
    if not _finite(z): return 'unmeasured', z
    return ('pass' if z < CUT['cen_z'] else 'fail'), z


def g_ses(ses, cut):
    if not _finite(ses, cut): return 'unmeasured', ses
    return ('pass' if ses > cut else 'fail'), ses


def overall(outcomes):
    """an event survives only if every gate passed; any unmeasured -> unmeasured; any fail -> fail."""
    o = list(outcomes)
    if any(x == 'fail' for x in o): return 'fail'
    if any(x != 'pass' for x in o): return 'unmeasured'
    return 'pass'
