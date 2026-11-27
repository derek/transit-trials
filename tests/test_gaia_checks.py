"""Gaia DR3 flags for survivors (tools/transit/gaia_checks.py, calibration/gaia_flags_v1.yaml).

Every flag must go red once on purpose (AGENTS.md), missing data must be 'not measured' (never a pass), and
because v1 is information only no check may change a verdict. Offline: archive look-ups are replaced by fakes.
"""
import os, sys

import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import gaia_checks as gc, pipeline  # noqa: E402
from transit.outcome import Check, PASS  # noqa: E402

SID = 5302862568373150208
CLEAN = dict(source_id=SID, ra=10.0, dec=-20.0, phot_g_mean_mag=11.0, ruwe=1.05, ipd_frac_multi_peak=0,
             ipd_gof_harmonic_amplitude=0.01, non_single_star=0, phot_variable_flag='NOT_AVAILABLE',
             rv_method_used=1, radial_velocity_error=0.5, rv_nb_transits=20)


def no_lookup(sid, table):
    raise AssertionError('a clean star must not trigger an archive look-up')


def empty_cone(**k):
    return pd.DataFrame(columns=['source_id', 'frequency', 'phot_g_mean_mag', 'sep'])


def by_test(checks):
    return {c.test: c for c in checks}


def run(row, P=26.6556, depth=5e-3, lookup=no_lookup, cone=empty_cone):
    return by_test(gc.run(dict(gaia=row), P=P, depth=depth, lookup=lookup, cone=cone))


def test_clean_star_nothing_flagged_and_all_info():
    out = run(dict(CLEAN))
    assert set(out) == {'gaia.ruwe', 'gaia.ipd_multi_peak', 'gaia.ipd_harmonic', 'gaia.companion', 'gaia.eb_target',
                        'gaia.eb_neighbour', 'gaia.rv_epoch_scatter', 'gaia.variability'}
    assert all(c.outcome == 'info' for c in out.values())
    assert all(c.extra['flag'] is False for c in out.values()), {k: c.reason for k, c in out.items()}


@pytest.mark.parametrize('col,val,test', [('ruwe', 2.5, 'gaia.ruwe'), ('ipd_frac_multi_peak', 40, 'gaia.ipd_multi_peak'),
                                          ('ipd_gof_harmonic_amplitude', 0.2, 'gaia.ipd_harmonic'),
                                          ('radial_velocity_error', 9.0, 'gaia.rv_epoch_scatter')])
def test_column_flags_go_red(col, val, test):
    out = run(dict(CLEAN, **{col: val}))
    assert out[test].extra['flag'] is True and out[test].outcome == 'info'


def test_orbit_at_transit_period_goes_red():
    # TOI-7761.01 (TIC 45636452): Gaia SB1 at 26.668 d, ruled out by hand in PR #22
    orbit = dict(source_id=SID, nss_solution_type='SB1', period=26.668486, period_error=0.0127,
                 semi_amplitude_primary=34.7)
    look = lambda sid, table: [orbit] if table == 'nss_two_body_orbit' else []
    c = run(dict(CLEAN, non_single_star=2), lookup=look)['gaia.companion']
    assert c.extra['flag'] is True and c.extra['period_match'] is True and 'matches the transit period' in c.reason
    c = run(dict(CLEAN, non_single_star=2), P=3.1, lookup=look)['gaia.companion']
    assert c.extra['flag'] is True and c.extra['period_match'] is False


def test_eb_target_and_neighbour_go_red():
    P = 2.5
    cone = lambda **k: pd.DataFrame([dict(source_id=SID, frequency=1 / P, phot_g_mean_mag=11.0, sep=0.1),
                                     dict(source_id=7, frequency=1 / (2 * P), phot_g_mean_mag=12.0, sep=30.0)])
    out = run(dict(CLEAN), P=P, depth=0.01, cone=cone)
    assert out['gaia.eb_target'].extra['flag'] is True
    assert out['gaia.eb_neighbour'].extra['flag'] is True


def test_variability_goes_red():
    look = lambda sid, table: [dict(best_class_name='ECL', best_class_score=0.6)] if table == 'vari_classifier_result' else []
    c = run(dict(CLEAN, phot_variable_flag='VARIABLE'), lookup=look)['gaia.variability']
    assert c.extra['flag'] is True and c.extra['gaia_class'] == 'ECL'


def test_missing_data_is_not_measured_never_pass():
    out = by_test(gc.run(dict(gaia=None, gaia_error='archive down'), P=3.0, depth=1e-3))
    assert out and all(c.outcome == 'info' and c.extra['flag'] is None for c in out.values())
    row = dict(CLEAN); row.pop('ruwe')
    assert run(row)['gaia.ruwe'].extra['flag'] is None


def test_archive_error_is_not_measured():
    def boom(**k):
        raise RuntimeError('TAP down')
    def bad(sid, table):
        raise RuntimeError('TAP down')
    out = run(dict(CLEAN, non_single_star=1, phot_variable_flag='VARIABLE'), lookup=bad, cone=boom)
    assert out['gaia.eb_target'].extra['flag'] is None and out['gaia.eb_neighbour'].extra['flag'] is None
    assert out['gaia.companion'].extra['flag'] is True and out['gaia.companion'].extra['orbits'] is None


def test_single_dip_needs_no_period():
    out = run(dict(CLEAN), P=None)
    assert out['gaia.eb_neighbour'].extra['flag'] is None


def test_flags_never_change_the_verdict():
    import yaml
    cal = yaml.safe_load(open(os.path.join(gc.CAL_DIR, 'deep_tests_v2.yaml')))
    base = [Check(t, PASS, 1.0, '', '') for t in cal['kill_tests']]
    flagged = [c for c in gc.run(dict(gaia=dict(CLEAN, ruwe=9.0, radial_velocity_error=20.0)), P=3.0, depth=1e-3,
                                 lookup=no_lookup, cone=empty_cone)]
    assert pipeline.overall(base + flagged, cal)[0] == pipeline.overall(base, cal)[0] == 'pass'
