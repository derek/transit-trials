"""Gaia rule-out tests (calibration/deep_tests_v4.yaml rule_out_tests, tools/transit/pipeline.rule_out).

Derek chose 'rule-out only' (2026-11-27): a clear Gaia warning rules a candidate out, but no warning or no Gaia
data for the star changes nothing. Each rule-out test must go red once on purpose (AGENTS.md), missing data must
never hold a candidate back, and the information-only flags must stay information only. Offline: fakes for the
archive look-ups.
"""
import os, sys

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import gaia_checks as gc, pipeline  # noqa: E402
from transit.outcome import Check, PASS, UNMEASURED  # noqa: E402
from test_gaia_checks import CLEAN, SID, empty_cone, no_lookup  # noqa: E402

CAL = os.path.join(os.path.dirname(__file__), '..', 'calibration')
V4 = yaml.safe_load(open(os.path.join(CAL, 'deep_tests_v4.yaml')))
V3 = yaml.safe_load(open(os.path.join(CAL, 'deep_tests_v3.yaml')))
KILL_PASS = [Check(t, PASS, 1.0, '', '') for t in V4['kill_tests']]


def verdict(gaia_row, cal=V4, P=26.6556, depth=5e-3, lookup=no_lookup, cone=empty_cone, base=None, mass=1.0):
    flags = gc.run(dict(gaia=gaia_row) if gaia_row is not None else {}, P=P, depth=depth, lookup=lookup, cone=cone)
    checks = (KILL_PASS if base is None else base) + [pipeline.rule_out(c, cal, mass) for c in flags]
    return pipeline.overall(checks, cal), {c.test: c for c in checks}


def orbit_lookup(period, K=34.7, kind='SB1'):
    orbit = dict(source_id=SID, nss_solution_type=kind, period=period, period_error=0.0127, semi_amplitude_primary=K,
                 eccentricity=0.0)
    return lambda sid, table: [orbit] if table == 'nss_two_body_orbit' else []


def test_v4_lists_exactly_the_validated_gaia_tests():
    assert V4['rule_out_tests'] == {'gaia.eb_neighbour': 'flag', 'gaia.rv_epoch_scatter': 'flag',
                                    'gaia.companion': 'heavy_companion'}
    assert V4['rule_out_min_companion_mjup'] == 13
    assert V4['kill_tests'] == V3['kill_tests']           # rule-out tests are not required tests
    assert not set(V4['rule_out_tests']) & set(V4['kill_tests'])


def test_clean_star_passes():
    (v, _), _ = verdict(dict(CLEAN))
    assert v == 'pass'


def test_rv_scatter_goes_red():
    (v, why), c = verdict(dict(CLEAN, radial_velocity_error=9.0))
    assert v == 'fail' and c['gaia.rv_epoch_scatter'].outcome == 'fail' and 'Ruled out by Gaia' in why


def test_orbit_at_transit_period_goes_red():
    # TOI-7761.01 (TIC 45636452): Gaia SB1 at 26.668 d, ruled out by hand in PR #22
    (v, why), c = verdict(dict(CLEAN, non_single_star=2), lookup=orbit_lookup(26.668486))
    assert v == 'fail' and c['gaia.companion'].outcome == 'fail' and 'matches the transit period' in why
    assert 'Jupiter masses' in why and c['gaia.companion'].extra['companion_min_mjup'] > 13


def test_planet_mass_orbit_at_transit_period_is_not_ruled_out():
    # WASP-18 b (TOI-185.01): Gaia SB1 at 0.9415 d, K = 1.94 km/s around a 1.2 Msun star: about 10 Jupiter masses
    (v, _), c = verdict(dict(CLEAN, non_single_star=2), P=0.941453, lookup=orbit_lookup(0.941468, K=1.94), mass=1.22)
    assert v == 'pass' and c['gaia.companion'].outcome == 'info' and c['gaia.companion'].extra['period_match'] is True
    assert 9 < gc.companion_min_mass_mjup(dict(nss_solution_type='SB1', period=0.941468, semi_amplitude_primary=1.94),
                                          1.22) < 11


def test_unknown_star_mass_does_not_rule_out():
    (v, _), _ = verdict(dict(CLEAN, non_single_star=2), lookup=orbit_lookup(26.668486), mass=None)
    assert v == 'pass'


def test_double_lined_orbit_is_a_star():
    (v, _), c = verdict(dict(CLEAN, non_single_star=2), lookup=orbit_lookup(26.668486, K=None, kind='SB2'), mass=None)
    assert v == 'fail' and 'double-lined' in c['gaia.companion'].reason


def test_orbit_at_another_period_is_information_only():
    (v, _), c = verdict(dict(CLEAN, non_single_star=2), P=3.1, lookup=orbit_lookup(26.668486))
    assert v == 'pass' and c['gaia.companion'].outcome == 'info' and c['gaia.companion'].extra['flag'] is True


def test_orbit_lookup_error_does_not_rule_out():
    def broken(sid, table):
        raise RuntimeError('archive down')
    (v, _), c = verdict(dict(CLEAN, non_single_star=2), lookup=broken)
    assert v == 'pass' and c['gaia.companion'].outcome == 'info'


def test_eb_neighbour_goes_red():
    import pandas as pd
    nb = pd.DataFrame([dict(source_id=SID + 1, frequency=1 / 26.6556, phot_g_mean_mag=12.0, sep=30.0)])
    (v, _), c = verdict(dict(CLEAN), cone=lambda **k: nb)
    assert v == 'fail' and c['gaia.eb_neighbour'].outcome == 'fail'


def test_no_gaia_data_never_holds_a_candidate_back():
    # no Gaia row at all, and a star with no RV measurement: everything 'not measured', verdict still 'pass'
    for row in (None, dict(CLEAN, rv_method_used=None, radial_velocity_error=None, rv_nb_transits=None)):
        (v, _), c = verdict(row)
        assert v == 'pass', row
        assert all(c[t].outcome == 'info' for t in V4['rule_out_tests'])


def test_rule_out_never_rescues_a_failed_or_unmeasured_kill_test():
    base = [Check(t, UNMEASURED if t == 'pixel.host' else PASS, None, '', '') for t in V4['kill_tests']]
    (v, _), _ = verdict(dict(CLEAN), base=base)
    assert v == 'unmeasured'


def test_info_only_flags_stay_info():
    (v, _), c = verdict(dict(CLEAN, ruwe=9.0, ipd_frac_multi_peak=40, ipd_gof_harmonic_amplitude=0.3))
    assert v == 'pass' and c['gaia.ruwe'].outcome == 'info'


def test_v3_unchanged():
    (v, _), c = verdict(dict(CLEAN, radial_velocity_error=9.0), cal=V3)
    assert v == 'pass' and c['gaia.rv_epoch_scatter'].outcome == 'info'
