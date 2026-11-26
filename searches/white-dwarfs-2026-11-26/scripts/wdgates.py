"""Cheap gates for the white-dwarf periodic search (this run only; cutoffs frozen in
calibration file wd_gates_v1.yaml once set from the null). Every gate returns
('pass'|'fail'|'unmeasured', value). Missing/NaN input is never a pass."""
import math, json

def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None

def g_sde(sde, cut):
    """W0: detection statistic above the upside-down null's maximum"""
    v = _num(sde)
    if v is None: return 'unmeasured', None
    return ('pass' if v > cut else 'fail'), v

def g_dipbump(Q, Q_other, cut):
    """W0r: dip power / bump power at the same period (sinusoids and pulsations give both)"""
    a, b = _num(Q), _num(Q_other)
    if a is None or b is None or b <= 0: return 'unmeasured', None
    r = a / b
    return ('pass' if r > cut else 'fail'), r

def g_known(P, known_periods, tol=0.003, nmax=10):
    """W0b: not at any n/m (n,m<=10) ratio of a known signal on this star (TOI, CTOI, TCE, literature).
    known_periods=None means the look-up failed -> unmeasured."""
    p = _num(P)
    if p is None or known_periods is None: return 'unmeasured', None
    for k in known_periods:
        k = _num(k)
        if not k: continue
        for n in range(1, nmax + 1):
            for m in range(1, nmax + 1):
                if abs(p / k - n / m) < tol * n / m:
                    return 'fail', f'{n}/{m} of {k}'
    return 'pass', None

def g_width(width_min, P, wmax=60.0):
    """W1: box length physically possible for a body transiting a white dwarf (<= 60 min, and not
    shorter than the shortest box allowed at that period)"""
    w, p = _num(width_min), _num(P)
    if w is None or p is None: return 'unmeasured', None
    dmin = max(2.0, 2.8 * p ** (1 / 3))
    return ('pass' if (dmin * 0.9 <= w <= wmax) else 'fail'), w

def g_sectors(persec_json, smin=2.0, nmin=2):
    """W2: the signal shows in at least nmin separate sectors at S/N > smin (one sector leaves
    nothing to check against -> unmeasured, which cannot pass)"""
    try:
        d = json.loads(persec_json) if isinstance(persec_json, str) else dict(persec_json)
    except Exception:
        return 'unmeasured', None
    vals = [_num(v) for v in d.values()]
    vals = [v for v in vals if v is not None]
    if len(vals) < nmin: return 'unmeasured', len(vals)
    good = sum(v > smin for v in vals)
    return ('pass' if good >= nmin else 'fail'), good

def g_single_dominance(frac_max, cut=0.5):
    """W3: no single transit carries more than half of the total signal"""
    v = _num(frac_max)
    if v is None: return 'unmeasured', None
    return ('pass' if v <= cut else 'fail'), v

def first_fail(results):
    """results: list of (name, (outcome, value)); return first non-pass (fail-closed)"""
    for name, (o, v) in results:
        if o != 'pass': return name, o, v
    return None
