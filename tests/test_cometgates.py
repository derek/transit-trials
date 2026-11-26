"""Go-red and fail-closed tests for the exocomet and crumbling-planet gates (cometgates.py).
Every gate must fail on a fake input built to fail it, and NaN / missing inputs must never pass."""
import math, os, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import cometgates as CG

CAL_DIR = os.path.join(HERE, '..', 'calibration')


def cal(name):
    return CG.load(os.path.join(CAL_DIR, name))      # a missing file must fail, not skip


GOOD_EVENT = dict(dchi2_rev=60, dchi2_sym=5, cov_pre=1, cov_post=1, edge_d=3, desat_dt=2, badq_frac=0,
                  scat_frac=0, bkg_z=0.5, cen_z=0.5, sap_ratio=1.0, bump_sig=2, amp=1e-3)
BAD = {'C2_coverage': dict(cov_pre=0.2), 'C3_edge': dict(edge_d=0.1), 'C4_flags': dict(desat_dt=0.05),
       'C5_background': dict(bkg_z=50), 'C6_centroid': dict(cen_z=50), 'C7_sap': dict(sap_ratio=0.02),
       'C8_flare': dict(bump_sig=9), 'P1_depth': dict(amp=0.2), 'S1_asymmetry': dict(dchi2_rev=-20)}


def test_good_event_passes():
    g = CG.comet_gates(GOOD_EVENT, 0.5, cal('exocomet_gates_v1.yaml'), 0)
    assert CG.first_fail(g) is None, g


@pytest.mark.parametrize('gate', sorted(BAD))
def test_comet_gate_goes_red(gate):
    e = dict(GOOD_EVENT, **BAD[gate])
    g = CG.comet_gates(e, 0.5, cal('exocomet_gates_v1.yaml'), 0)
    assert g[gate] == 'fail'


def test_repeats_goes_red():
    c = cal('exocomet_gates_v1.yaml')
    assert CG.comet_gates(GOOD_EVENT, 0.5, c, 5)['R1_repeats'] == 'fail'
    assert CG.comet_gates(GOOD_EVENT, 0.5, c, None)['R1_repeats'] == 'unmeasured'


def test_common_mode_goes_red():
    g = CG.comet_gates(GOOD_EVENT, 1e-6, cal('exocomet_gates_v1.yaml'))
    assert g['C1_common_mode'] == 'fail'


@pytest.mark.parametrize('key', sorted(GOOD_EVENT))
@pytest.mark.parametrize('bad', [None, float('nan'), 'x'])
def test_comet_missing_never_passes(key, bad):
    e = dict(GOOD_EVENT); e[key] = bad
    g = CG.comet_gates(e, 0.5, cal('exocomet_gates_v1.yaml'), 0)
    assert CG.first_fail(g) is not None


def test_comet_nan_common_mode_unmeasured():
    g = CG.comet_gates(GOOD_EVENT, float('nan'), cal('exocomet_gates_v1.yaml'))
    assert g['C1_common_mode'] == 'unmeasured' and CG.first_fail(g) == 'C1_common_mode'


GOOD_PEAK = dict(sec_sigma=0.5, oot_chi2r=1.2, n_tr=40, depth=3e-3, P=1.0, dur=0.06,
                 tr_chi2r=8, sec_chi2r=6, tail_sigma=4)
BADP = {'G1_secondary': dict(sec_sigma=8), 'G1_oot': dict(oot_chi2r=40), 'G2_count': dict(n_tr=2),
        'G3_depth': dict(depth=0.2), 'G4_duration': dict(dur=1.5)}


def _ccal():
    return cal('crumbling_gates_v1.yaml')


def test_good_peak_passes():
    g = CG.crumble_gates(GOOD_PEAK, 100.0, False, _ccal(), 2.0, 0.1)
    assert CG.first_fail(g) is None, g


@pytest.mark.parametrize('gate', sorted(BADP))
def test_crumble_gate_goes_red(gate):
    g = CG.crumble_gates(dict(GOOD_PEAK, **BADP[gate]), 100.0, False, _ccal(), 2.0, 0.1)
    assert g[gate] == 'fail'


def test_crumble_ratio_and_known_go_red():
    c = _ccal()
    assert CG.crumble_gates(GOOD_PEAK, 1.0, False, c, 2.0)['G0_ratio'] == 'fail'
    assert CG.crumble_gates(GOOD_PEAK, 100.0, True, c, 2.0)['G0b_known'] == 'fail'
    assert CG.crumble_gates(GOOD_PEAK, 100.0, None, c, 2.0)['G0b_known'] == 'unmeasured'


@pytest.mark.parametrize('key', sorted(set(GOOD_PEAK) - {'tr_chi2r', 'sec_chi2r', 'tail_sigma'}))
def test_crumble_missing_never_passes(key):
    p = dict(GOOD_PEAK); p[key] = float('nan')
    assert CG.first_fail(CG.crumble_gates(p, 100.0, False, _ccal(), 2.0, 0.1)) is not None


def test_crumble_single_event_goes_red():
    c = _ccal()
    assert CG.crumble_gates(GOOD_PEAK, 100.0, False, c, 2.0, 0.9)['G1_single'] == 'fail'
    assert CG.crumble_gates(GOOD_PEAK, 100.0, False, c, 2.0, None)['G1_single'] == 'unmeasured'


def test_crumble_missing_density_unmeasured():
    g = CG.crumble_gates(GOOD_PEAK, 100.0, False, _ccal(), None)
    assert g['G4_duration'] == 'unmeasured'


def test_class():
    c = _ccal()
    assert CG.crumble_class(GOOD_PEAK, c) == 'variable'
    assert CG.crumble_class(dict(GOOD_PEAK, tr_chi2r=1, sec_chi2r=1, tail_sigma=0), c) == 'steady'
    assert CG.crumble_class({}, c) == 'unmeasured'


def test_known_answer_bd05_4868_passes():
    """BD+05 4868 Ab (Hon et al. 2025), measured by search_D.py: must pass every gate and class 'variable'."""
    import json
    d = json.load(open(os.path.join(HERE, '..', 'searches', 'exocomets-crumbling-2026-11-26', 'data', 'bd_gates.json')))
    assert all(v == 'pass' for v in d['gates'].values()) and d['class'] == 'variable'
