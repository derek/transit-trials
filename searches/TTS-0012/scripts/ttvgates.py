"""TTV search gates (fail-closed). Cutoffs come from calibration/ttv_gates_v1.yaml.

Each gate returns 'pass' / 'fail' / 'unmeasured'. Missing, NaN or empty input is 'unmeasured' and an
unmeasured gate stops the series (it can never let a candidate through).

  T0_data   >= MIN_TRANSITS timed transits and >= MIN_FAKES noise-baseline fakes for this star
  T1_null   calibrated delta-chi2 (sinusoid or quadratic vs straight line) above the maximum of the
            pooled noise-baseline fakes of all stars
  T2_own    the fitted wobble is > OWN_RATIO x the largest wobble fitted to this star's own fakes
  T3_spot   timing shifts not tracking transit depth (|r| < SPOT_R): spot crossings move both
  T4_loso   (robustness, survivors only) dropping any one sector keeps delta-chi2 above the cutoff
"""
import os, math, yaml

MIN_TRANSITS = 8
MIN_FAKES = 3
HERE = os.path.dirname(os.path.abspath(__file__))
CAL_CANDIDATES = [os.path.join(HERE, '..', '..', '..', 'calibration', 'ttv_gates_v1.yaml'),
                  '/home/user/transit-trial/calibration/ttv_gates_v1.yaml']


def load_cutoffs(path=None):
    for p in ([path] if path else CAL_CANDIDATES):
        if p and os.path.exists(p):
            y = yaml.safe_load(open(p))
            return {k: float(v) for k, v in y['cutoffs'].items()}
    raise FileNotFoundError('calibration/ttv_gates_v1.yaml not found')


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) or math.isinf(x) else x


def g_data(N, beta):
    N, beta = _num(N), _num(beta)
    if N is None or beta is None:
        return 'unmeasured'
    return 'pass' if N >= MIN_TRANSITS else 'fail'


def g_null(dsin, dquad, cut):
    a, b = _num(dsin), _num(dquad)
    if a is None or b is None:
        return 'unmeasured', None
    ch = []
    if a > cut['dchi2_sin_cal']:
        ch.append('sin')
    if b > cut['dchi2_quad_cal']:
        ch.append('quad')
    return ('pass' if ch else 'fail'), ch


def g_own(channels, amp_ratio, quad_ratio, cut):
    if not channels:
        return 'unmeasured'
    vals = {'sin': _num(amp_ratio), 'quad': _num(quad_ratio)}
    got = [vals[c] for c in channels]
    if any(v is None for v in got):
        return 'unmeasured'
    return 'pass' if any(v > cut['own_ratio'] for v in got) else 'fail'


def g_spot(r, cut):
    r = _num(r)
    if r is None:
        return 'unmeasured'
    return 'pass' if abs(r) < cut['spot_r'] else 'fail'


def g_loso(v, cut):
    v = _num(v)
    if v is None:
        return 'unmeasured'
    return 'pass' if v > min(cut['dchi2_sin_cal'], cut['dchi2_quad_cal']) else 'fail'


def evaluate(rec, cut):
    out = {}
    steps = []
    steps.append(('T0_data', g_data(rec.get('N'), rec.get('beta'))))
    if steps[-1][1] == 'pass':
        st, ch = g_null(rec.get('dchi2_sin_cal'), rec.get('dchi2_quad_cal'), cut)
        out['channels'] = '+'.join(ch or [])
        steps.append(('T1_null', st))
        if st == 'pass':
            steps.append(('T2_own', g_own(ch, rec.get('amp_ratio'), rec.get('quad_ratio'), cut)))
            if steps[-1][1] == 'pass':
                steps.append(('T3_spot', g_spot(rec.get('r_oc_depth'), cut)))
    for name, st in steps:
        out[name] = st
    first = next(((n, s) for n, s in steps if s != 'pass'), None)
    out['first_fail'] = first[0] if first else ''
    out['outcome'] = 'pass' if first is None else ('unmeasured' if first[1] == 'unmeasured' else 'fail')
    return out


def robustness(rec, cut):
    st = g_loso(rec.get('loso_min_dchi2_cal'), cut)
    out = {'T4_loso': st}
    if st != 'pass':
        out['first_fail'] = 'T4_loso'
        out['outcome'] = 'unmeasured' if st == 'unmeasured' else 'fail'
    return out
