"""TTV search gates (searches/ttv-search-2026-11-26/scripts/ttvgates.py): go-red and fail-closed."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'searches', 'ttv-search-2026-11-26', 'scripts'))
import ttvgates as g
NAN = float('nan')
CUT = g.load_cutoffs()
GOOD = dict(N=30, beta=1.2, dchi2_sin_cal=CUT['dchi2_sin_cal'] * 10, dchi2_quad_cal=0.0,
            amp_ratio=CUT['own_ratio'] * 3, quad_ratio=0.1, r_oc_depth=0.0)


def test_cutoffs_are_frozen_values():
    assert CUT['own_ratio'] == 5.0 and CUT['spot_r'] == 0.5
    assert CUT['dchi2_sin_cal'] > 0 and CUT['dchi2_quad_cal'] > 0


def test_good_passes():
    assert g.evaluate(GOOD, CUT)['outcome'] == 'pass'


def test_each_gate_goes_red():
    assert g.evaluate(dict(GOOD, N=5), CUT)['first_fail'] == 'T0_data'
    assert g.evaluate(dict(GOOD, dchi2_sin_cal=CUT['dchi2_sin_cal'] * 0.9), CUT)['first_fail'] == 'T1_null'
    assert g.evaluate(dict(GOOD, amp_ratio=CUT['own_ratio'] * 0.9), CUT)['first_fail'] == 'T2_own'
    assert g.evaluate(dict(GOOD, r_oc_depth=0.8), CUT)['first_fail'] == 'T3_spot'
    assert g.robustness(dict(GOOD, loso_min_dchi2_cal=1.0), CUT)['outcome'] == 'fail'


def test_quadratic_channel():
    r = dict(GOOD, dchi2_sin_cal=0.0, dchi2_quad_cal=CUT['dchi2_quad_cal'] * 2, quad_ratio=CUT['own_ratio'] * 2, amp_ratio=0.0)
    assert g.evaluate(r, CUT)['outcome'] == 'pass'
    # the own-noise ratio of the channel that passed is the one that counts
    assert g.evaluate(dict(r, quad_ratio=1.0, amp_ratio=100.0), CUT)['first_fail'] == 'T2_own'


def test_fail_closed():
    for k in ['N', 'beta', 'dchi2_sin_cal', 'dchi2_quad_cal', 'amp_ratio', 'r_oc_depth']:
        for bad in (None, NAN, 'x'):
            out = g.evaluate(dict(GOOD, **{k: bad}), CUT)
            assert out['outcome'] == 'unmeasured', (k, bad, out)
    assert g.robustness(dict(GOOD, loso_min_dchi2_cal=NAN), CUT)['outcome'] == 'unmeasured'
    assert g.g_own([], 10, 10, CUT) == 'unmeasured'
