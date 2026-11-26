"""Gaia vetting gates (tools/vetting_gates.py, calibration/vetting_gates_v1.yaml).

- known answers: the gates reproduce the study's outcomes on 10 real TOIs (planets pass, false positives fail);
- go-red: a clean input broken in exactly the way each gate checks must fail;
- fail-closed: empty, NaN or missing inputs give UNMEASURED, never PASS;
- mutation canaries: loosening each rule (tolerance, brightness rule, cut) must change a known answer.
"""
import copy, json, math, os
import pytest
import vetting_gates as vg

CAL = vg.load(1)
HERE = os.path.dirname(os.path.abspath(__file__))
KA = json.load(open(os.path.join(HERE, 'vetting_known_answers.json')))['cases']


@pytest.mark.parametrize('c', KA, ids=[str(c['TOI']) for c in KA])
def test_known_answers(c):
    out, _, _ = vg.gaia_eb_neighbour(c['P'], c['depth'], c['target_g'], c['ebs'], CAL)
    assert out == c['expect_eb']
    out, _, _ = vg.gaia_rv_scatter(c['gaia'], CAL)
    assert out == c['expect_rv']
    out, _, _ = vg.gaia_rv_katz(c['gaia'], CAL)
    assert out == c['expect_katz']


def test_known_planets_pass_and_fps_fail():
    for c in KA:
        eb, _, _ = vg.gaia_eb_neighbour(c['P'], c['depth'], c['target_g'], c['ebs'], CAL)
        rv, _, _ = vg.gaia_rv_scatter(c['gaia'], CAL)
        if c['disposition'] in ('CP', 'KP'):
            assert eb != 'fail' and rv != 'fail'
        else:
            assert 'fail' in (eb, rv)


# --- go-red -------------------------------------------------------------------------------------
EB_OK = [dict(source_id=1, frequency=1 / 3.3, sep=40.0, phot_g_mean_mag=13.0)]


def test_eb_neighbour_goes_red_at_each_ratio():
    for k in (1, 2, 0.5):
        P = 3.3 * k
        assert vg.gaia_eb_neighbour(P, 0.01, 12.0, EB_OK, CAL)[0] == 'fail'


def test_eb_neighbour_passes_unrelated_period_and_faint_star():
    assert vg.gaia_eb_neighbour(4.1, 0.01, 12.0, EB_OK, CAL)[0] == 'pass'            # period differs
    assert vg.gaia_eb_neighbour(3.3, 0.5, 12.0, EB_OK, CAL)[0] == 'pass'             # neighbour too faint for a 50% dip
    near = [dict(EB_OK[0], sep=1.0)]
    assert vg.gaia_eb_neighbour(3.3, 0.01, 12.0, near, CAL)[0] == 'pass'            # < 2": that is the target itself


def test_rv_scatter_goes_red():
    row = dict(rv_method_used=1, radial_velocity_error=3.0, rv_nb_transits=20)       # scatter 10.7 km/s
    assert vg.gaia_rv_scatter(row, CAL)[0] == 'fail'
    row['radial_velocity_error'] = 0.5                                              # 1.8 km/s
    assert vg.gaia_rv_scatter(row, CAL)[0] == 'pass'


def test_katz_goes_red():
    assert vg.gaia_rv_katz(dict(rv_chisq_pvalue=1e-5, rv_renormalised_gof=8, rv_nb_transits=15), CAL)[0] == 'fail'
    assert vg.gaia_rv_katz(dict(rv_chisq_pvalue=0.3, rv_renormalised_gof=1, rv_nb_transits=15), CAL)[0] == 'pass'


# --- fail-closed --------------------------------------------------------------------------------
@pytest.mark.parametrize('args', [
    (None, 0.01, 12.0, EB_OK), (3.3, None, 12.0, EB_OK), (3.3, 0.01, None, EB_OK), (3.3, 0.01, 12.0, None),
    (math.nan, 0.01, 12.0, EB_OK), (3.3, -0.01, 12.0, EB_OK), (0, 0.01, 12.0, EB_OK)])
def test_eb_fail_closed(args):
    assert vg.gaia_eb_neighbour(*args, CAL)[0] == 'unmeasured'


def test_eb_empty_list_is_a_measured_pass():
    # an answered query with no EBs is a real "no neighbour" (the query ran); a failed query must be passed as None
    assert vg.gaia_eb_neighbour(3.3, 0.01, 12.0, [], CAL)[0] == 'pass'


@pytest.mark.parametrize('row', [None, {}, dict(rv_method_used=2, radial_velocity_error=9, rv_nb_transits=20),
                                 dict(rv_method_used=1, radial_velocity_error=math.nan, rv_nb_transits=20),
                                 dict(rv_method_used=1, radial_velocity_error=1.0, rv_nb_transits=None)])
def test_rv_fail_closed(row):
    assert vg.gaia_rv_scatter(row, CAL)[0] == 'unmeasured'
    assert vg.gaia_rv_katz(row, CAL)[0] == 'unmeasured'      # none of these rows has the Katz columns


# --- mutation canaries --------------------------------------------------------------------------
def _ka_eb_outcomes(cal):
    return [vg.gaia_eb_neighbour(c['P'], c['depth'], c['target_g'], c['ebs'], cal)[0] for c in KA]


def test_canary_tolerance_matters():
    base = _ka_eb_outcomes(CAL)
    cal = copy.deepcopy(CAL); cal['gates']['gaia_eb_neighbour']['tolerance'] = 1e-9
    assert _ka_eb_outcomes(cal) != base          # without a working period match, the known FPs pass


def test_canary_ratios_matter():
    cal = copy.deepcopy(CAL); cal['gates']['gaia_eb_neighbour']['ratios'] = [1]
    assert vg.gaia_eb_neighbour(6.6, 0.01, 12.0, EB_OK, cal)[0] == 'pass'
    assert vg.gaia_eb_neighbour(6.6, 0.01, 12.0, EB_OK, CAL)[0] == 'fail'


def test_canary_rv_cut_matters():
    cal = copy.deepcopy(CAL); cal['gates']['gaia_rv_scatter']['cut_kms'] = 1e9
    fps = [c for c in KA if c['expect_rv'] == 'fail']
    assert fps and all(vg.gaia_rv_scatter(c['gaia'], cal)[0] == 'pass' for c in fps)
