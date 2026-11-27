"""Cheap gates for the hot-subdwarf periodic search (cutoffs frozen in calibration/sdb_gates_v1.yaml).
Adapted from the white-dwarf gates (searches/white-dwarfs-2026-11-26/scripts/wdgates.py); the only change is
the allowed box length, which follows the size of a hot subdwarf (R ~ 0.2 Rsun) instead of a white dwarf.
Every gate returns ('pass'|'fail'|'unmeasured', value). Missing/NaN input is never a pass."""
import math, json

def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None

def dmin_min(P):
    """shortest physical box (min): 0.3 x central-transit length 28 P^(1/3) min of a small body"""
    return max(2.0, 8.4 * P ** (1 / 3))

def wmax_min(P):
    """longest box (min): a red-dwarf-sized companion, 84 P^(1/3) min, and at most 25% of the period"""
    return min(84.0 * P ** (1 / 3), 0.25 * P * 1440)

def g_sde(sde, cut):
    """S0: detection statistic above the upside-down null's maximum after the other gates"""
    v = _num(sde)
    if v is None: return 'unmeasured', None
    return ('pass' if v > cut else 'fail'), v

def g_dipbump(Q, Q_other, cut):
    """S0r: dip power / bump power at the same period (pulsations and smooth waves give both)"""
    a, b = _num(Q), _num(Q_other)
    if a is None or b is None or b <= 0: return 'unmeasured', None
    r = a / b
    return ('pass' if r > cut else 'fail'), r

def g_width(width_min, P):
    """S1: box length physically possible for a body crossing a hot subdwarf at this period"""
    w, p = _num(width_min), _num(P)
    if w is None or p is None or p <= 0: return 'unmeasured', None
    return ('pass' if (0.9 * dmin_min(p) <= w <= wmax_min(p)) else 'fail'), w

def g_sector_dominance(persec_json, cut=0.6, nmin=2):
    """S2: at least nmin sectors and no sector carries more than `cut` of the summed S/N^2
    (one sector leaves nothing to check against -> unmeasured, which cannot pass)"""
    try:
        d = json.loads(persec_json) if isinstance(persec_json, str) else dict(persec_json)
    except Exception:
        return 'unmeasured', None
    v = [_num(x) for x in d.values()]
    if any(x is None for x in v) or len(v) < nmin: return 'unmeasured', len(v)
    s2 = [max(x, 0.0) ** 2 for x in v]
    if sum(s2) <= 0: return 'unmeasured', None
    f = max(s2) / sum(s2)
    return ('pass' if f <= cut else 'fail'), f

def g_known(P, known_periods, tol=0.003, nmax=10):
    """S0b: not at any n/m (n,m<=10) ratio of a known period of this star (VSX, literature, TOI/TCE).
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

def first_fail(results):
    for name, (o, v) in results:
        if o != 'pass': return name, o, v
    return None
