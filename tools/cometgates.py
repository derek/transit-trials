"""Fail-closed gates for the exocomet (asymmetric single-dip) and crumbling-planet searches.

Each gate returns 'pass', 'fail' or 'unmeasured'. A missing / NaN input is always 'unmeasured',
and an unmeasured gate can never let a candidate through. Cutoffs come from a calibration yaml
(calibration/exocomet_gates_v1.yaml, crumbling_gates_v1.yaml); none are written in here.
"""
import math
import yaml


def load(path):
    with open(path) as f:
        return yaml.safe_load(f)


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _cmp(x, ok):
    v = _num(x)
    if v is None:
        return 'unmeasured'
    return 'pass' if ok(v) else 'fail'


# ---------- exocomet single events ----------
def comet_gates(e, cm_p, cal, n_repeat=None):
    """e: event dict from search_E.py; cm_p: common-mode Poisson p for its sector/camera/time."""
    c = cal['comet']
    g = {}
    g['C0_metrics'] = 'pass' if _num(e.get('dchi2_rev')) is not None else 'unmeasured'
    g['C1_common_mode'] = _cmp(cm_p, lambda v: v >= c['common_mode_p_min'])
    cp, cq = _num(e.get('cov_pre')), _num(e.get('cov_post'))
    g['C2_coverage'] = 'unmeasured' if cp is None or cq is None else (
        'pass' if min(cp, cq) >= c['coverage_min'] else 'fail')
    g['C3_edge'] = _cmp(e.get('edge_d'), lambda v: v >= c['edge_min_d'])
    dd, bf, sf = (_num(e.get(k)) for k in ('desat_dt', 'badq_frac', 'scat_frac'))
    g['C4_flags'] = 'unmeasured' if None in (dd, bf, sf) else (
        'pass' if (dd >= c['desat_min_d'] and bf <= c['flag_frac_max'] and sf <= c['flag_frac_max']) else 'fail')
    g['C5_background'] = _cmp(e.get('bkg_z'), lambda v: v < c['bkg_z_max'])
    g['C6_centroid'] = _cmp(e.get('cen_z'), lambda v: v < c['cen_z_max'])
    g['C7_sap'] = _cmp(e.get('sap_ratio'), lambda v: c['sap_ratio'][0] <= v <= c['sap_ratio'][1])
    g['C8_flare'] = _cmp(e.get('bump_sig'), lambda v: v < c['bump_sig_max'])
    dr, ds = _num(e.get('dchi2_rev')), _num(e.get('dchi2_sym'))
    g['S1_asymmetry'] = 'unmeasured' if dr is None or ds is None else (
        'pass' if dr >= c['dchi2_rev_min'] else 'fail')   # dchi2_sym is recorded, not gated (beta Pic fails it)
    g['P1_depth'] = _cmp(e.get('amp'), lambda v: 0 < v <= c['depth_max'])
    g['R1_repeats'] = _cmp(n_repeat, lambda v: v <= c['repeat_max'])
    return g


def first_fail(g, order=None):
    """First gate that is not 'pass' (fail beats unmeasured in reporting order), or None if all pass."""
    keys = order or list(g)
    for k in keys:
        if g[k] == 'fail':
            return k
    for k in keys:
        if g[k] != 'pass':
            return k
    return None


# ---------- crumbling planets (periodic, variable depth) ----------
def crumble_gates(p, ratio, known, cal, star_rho=None, single_share=None):
    """p: peak dict from search_D.py; ratio: dip/bump ratio; known: True/False/None (cross-match)."""
    c = cal['crumble']
    g = {}
    g['G0_ratio'] = _cmp(ratio, lambda v: v > c['ratio_min'])
    g['G0b_known'] = 'unmeasured' if known is None else ('fail' if known else 'pass')
    g['G1_secondary'] = _cmp(p.get('sec_sigma'), lambda v: v < c['secondary_sigma_max'])
    g['G1_oot'] = _cmp(p.get('oot_chi2r'), lambda v: v < c['oot_chi2r_max'])
    g['G2_count'] = _cmp(p.get('n_tr'), lambda v: v >= c['n_tr_min'])
    g['G3_depth'] = _cmp(p.get('depth'), lambda v: 0 < v <= c['depth_max'])
    P, dur = _num(p.get('P')), _num(p.get('dur'))
    rho = _num(star_rho)
    if P is None or dur is None or rho is None or rho <= 0:
        g['G4_duration'] = 'unmeasured'
    else:
        # central-transit duration for a circular orbit: T ~ P/pi * (3 pi / (G rho P^2))^(1/3)
        G = 6.674e-8
        a_over_r = (G * rho * 1.408 * (P * 86400) ** 2 / (3 * math.pi)) ** (1 / 3)   # rho in solar units
        texp = P / math.pi / a_over_r if a_over_r > 1 else float('nan')
        ratio_d = dur / texp if texp == texp and texp > 0 else None
        g['G4_duration'] = _cmp(ratio_d, lambda v: c['dur_ratio'][0] <= v <= c['dur_ratio'][1])
    g['G1_single'] = _cmp(single_share, lambda v: v < c['single_share_max'])
    return g


def crumble_class(p, cal):
    """'variable' (depth changes or a tail: crumbling-planet-like), 'steady', or 'unmeasured'."""
    c = cal['crumble']
    v = [_num(p.get(k)) for k in ('tr_chi2r', 'sec_chi2r', 'tail_sigma')]
    if all(x is None for x in v):
        return 'unmeasured'
    tr, sc, tl = v
    if (tr is not None and tr > c['var_chi2r_min']) or (sc is not None and sc > c['var_chi2r_min']) \
            or (tl is not None and tl > c['tail_sigma_min']):
        return 'variable'
    return 'steady'
