"""Fixes from the 2026-11-27 referee-style review (kept outside the public repo). Offline.

1. NASA's full-frame detection reports (TESS-SPOC DV products) are checked: known.ffi_tce.
2. TRICERATOPS is tied to the final fit, repeated, and its inputs are written down.
3. An outage line in a tool's log means unmeasured, never a pass.
4. The density test's circular-orbit assumption is stated: stellar.density_eccentric.
Every check here is made to fail (or flag) once on purpose.
"""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import known, pipeline, star, vetters                     # noqa: E402
from transit.outcome import INFO, PASS, UNMEASURED, outage_in         # noqa: E402

DV_XML = b'''<?xml version="1.0"?>
<dv:dvTargetResults xmlns:dv="http://www.nasa.gov/2018/TESS/DV" ticId="38699429">
 <dv:planetResults planetNumber="1">
  <dv:allTransitsFit><dv:modelParameters>
    <dv:modelParameter name="transitDepthPpm" value="31660.05" uncertainty="3479.54"/>
  </dv:modelParameters></dv:allTransitsFit>
  <dv:planetCandidate orbitalPeriodInDays="11.718294" epochTjd="2970.0709" maxMultipleEventSigma="11.936449"
     observedTransitCount="16" suspectedEclipsingBinary="false"/>
 </dv:planetResults>
</dv:dvTargetResults>'''


def _row():
    return dict(products=[dict(obs_id='hlsp_tess-spoc_tess_phot_0000000038699429-s0056-s0069_tess_v1_dvt', uri='x',
                               tces=known.parse_dv_xml(DV_XML))], _fetched_utc='2026-11-27T00:00:00Z')


# ---- 1. NASA full-frame detection list ----
def test_dv_xml_is_read():
    (t,) = known.parse_dv_xml(DV_XML)
    assert t['period'] == pytest.approx(11.718294) and t['mes'] == pytest.approx(11.936449)
    assert t['n_transits'] == 16 and t['eb_flag'] is False and t['depth_ppm'] == pytest.approx(31660.05)


@pytest.mark.parametrize('P,flag', [(11.718161, True),        # the case the review found: same signal
                                    (23.43632, True),         # twice the period still matches (ratio 1/2)
                                    (7.3, False)])            # an unrelated period does not
def test_ffi_check_matches_period(P, flag):
    c = known.ffi_check(38699429, P, row=_row())
    assert c.outcome == INFO and c.extra['flag'] is flag
    assert ('not new' in c.reason) is flag


def test_ffi_check_single_dip_reports_any_detection():
    assert known.ffi_check(1, None, row=_row()).extra['flag'] is True


def test_ffi_check_no_report():
    c = known.ffi_check(1, 5.0, row=dict(products=[], _fetched_utc='2026-11-27T00:00:00Z'))
    assert c.outcome == INFO and c.extra['flag'] is False and c.value == 0


def test_ffi_check_outage_is_not_measured(monkeypatch):
    def down(tics):
        raise known._data.lc.FetchError('MAST 503')
    monkeypatch.setattr(known, 'ffi_tces', down)
    c = known.ffi_check(1, 5.0)
    assert c.outcome == INFO and c.extra['flag'] is None and c.reason.startswith('not measured')
    # a half-read row (no product list) is an outage too, not "no detection"
    assert known.ffi_check(1, 5.0, row={}).extra['flag'] is None


# ---- 3. outage lines in a tool's log ----
@pytest.mark.parametrize('text,hit', [('Archive down for maintenance', True), ('HTTP 503 Service Unavailable', True),
                                      ('Max retries exceeded with url', True), ('all good\n100%', False), ('', False),
                                      (None, False)])
def test_outage_in(text, hit):
    assert bool(outage_in(text)) is hit


# ---- 2. TRICERATOPS: many runs, both numbers, log read, inputs kept ----
def _res(runs, log='', nfpp_below=0.001):
    return vetters._triceratops_result(runs, log, 0.015, nfpp_below, 'lab', dict(depth=0.01), [])


def test_triceratops_mean_of_runs_is_judged():
    c = _res([(0.001, 0.0001)] * 19 + [(0.5, 0.0001)])          # one lucky/unlucky run must not decide
    assert c.outcome == INFO and c.value == pytest.approx(0.02595) and len(c.extra['runs']) == 20
    assert c.extra['FPP_range'] == [0.001, 0.5] and c.extra['inputs'] == dict(depth=0.01)
    assert _res([(0.001, 0.0001)] * 20).outcome == PASS


def test_triceratops_needs_nfpp_too():
    assert _res([(0.001, 0.01)] * 3).outcome == INFO             # low FPP, nearby-star odds too high: not validated
    assert _res([(0.001, 0.01)] * 3, nfpp_below=None).outcome == PASS   # the old FPP-only rule, for old calibration files


@pytest.mark.parametrize('log', ['Archive down for maintenance', 'TRILEGAL unavailable; continuing',
                                 'Could not obtain a field-star population', 'DEB scenario will be skipped'])
def test_triceratops_degraded_log_is_unmeasured(log):
    c = _res([(0.001, 0.0001)] * 20, log=log)                    # numbers that would validate
    assert c.outcome == UNMEASURED and c.value is None


def test_triceratops_nonfinite_or_empty_is_unmeasured():
    assert _res([(float('nan'), 0.0)]).outcome == UNMEASURED
    assert _res([]).outcome == UNMEASURED


def test_triceratops_inputs_follow_the_fit_and_one_cadence():
    rng = np.random.default_rng(0)
    P, t0, dur = 5.0, 1.0, 0.1
    t = np.concatenate([np.arange(0, 50, 30 / 1440.), np.arange(3000, 3050, 200 / 86400.)])
    s = np.concatenate([np.full(2400, 5), np.full(len(t) - 2400, 60)])
    f = 1 + np.where(s == 5, 0.001, 0.004) * rng.standard_normal(len(t))
    V = dict(P=P, t0=t0, dur_h=dur * 24, depth=0.0236)           # the stale depth from the vetting record
    fr = dict(P=5.0001, t0=1.0002, k=0.17)
    ph, fl, err, P_used, depth, kw = pipeline._triceratops_inputs(t, f, s, 0.003, V, fr, 0.0236)
    assert P_used == 5.0001 and depth == pytest.approx(0.0289) and kw['inputs']['source'].startswith('final fit')
    assert kw['inputs']['exposure_seconds'] == 200 and kw['exptime'] == pytest.approx(200 / 86400.)
    assert len(ph) == kw['inputs']['points_by_exposure_seconds'][200]      # only the 200-s points are passed
    assert err == pytest.approx(0.004, rel=0.15)                 # that cadence's own scatter, not the all-data 0.003
    # no fit: falls back to the vetting record and says so
    *_, P2, d2, kw2 = pipeline._triceratops_inputs(t, f, s, 0.003, V, None, 0.0236)
    assert P2 == P and d2 == 0.0236 and kw2['inputs']['source'] == 'vetting record'


# ---- 4. oval orbits ----
def test_eccentricity_needed():
    sm = dict(rho=1.0, rho_e=0.05)
    same = star.eccentricity_needed(dict(rho=1.02, rho_e=0.05), sm)
    assert same.outcome == INFO and same.value < 0.02 and same.extra['flag'] is False and same.extra['e_min_lo'] == 0.0
    off = star.eccentricity_needed(dict(rho=8.0, rho_e=0.4), sm)     # transit reads the star 8 times too dense
    assert off.outcome == INFO and off.value == pytest.approx(0.6, abs=0.01) and off.extra['flag'] is True
    # the formula, checked forwards: e = 0.6 at closest approach gives (1 + e)^3 / (1 - e^2)^1.5 = 8
    assert (1 + 0.6) ** 3 / (1 - 0.6 ** 2) ** 1.5 == pytest.approx(8.0)
    low = star.eccentricity_needed(dict(rho=0.125, rho_e=0.006), sm)
    assert low.value == pytest.approx(0.6, abs=0.01) and 'less dense' in low.reason


def test_eccentricity_missing_inputs_not_measured():
    for fit, sm in [(None, dict(rho=1, rho_e=.1)), (dict(rho=float('nan')), dict(rho=1, rho_e=.1)), (dict(rho=1.0, rho_e=.1), None)]:
        c = star.eccentricity_needed(fit, sm)
        assert c.outcome == INFO and c.value is None and c.extra['flag'] is None


# ---- wiring: the new behaviour is switched on by calibration keys, so older calibration files run as before ----
import yaml                                                           # noqa: E402
from transit import fit, pixels                                       # noqa: E402
from transit.outcome import Check                                     # noqa: E402

V3 = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), '..', 'calibration', 'deep_tests_v3.yaml')))
NEW = dict(V3, eccentricity=dict(flag_e_min=0.3), ffi_tce=dict(max_n_m=10, tolerance=0.003),
           triceratops=dict(validate_below=0.015, nfpp_below=0.001, n_runs=20, use_final_fit=True))
VREC = dict(P=3.0, t0=2000.3, dur_h=2.4, depth=0.002)


def _stub(monkeypatch):
    calls = []
    t = np.linspace(2000, 2027, 2000)
    L = dict(t=t, f=np.ones_like(t), s=np.where(t < 2013.5, 40, 41))
    monkeypatch.setattr(pipeline.periodic, 'prep', lambda L, star=None: (L['t'], L['f'], 1e-3, None))
    monkeypatch.setattr(star, 'measure', lambda st, **kw: {'rho': 1.0, 'rho_e': 0.1})
    monkeypatch.setattr(star, 'density_check', lambda fr, sm, cal: Check('stellar.density_match', PASS, 1.0))
    monkeypatch.setattr(fit, 'fit_periodic', lambda *a, **k: {'k': 0.05, 'P': 3.0002, 't0': 2000.31, 'rho': 1.1, 'rho_e': 0.1})
    monkeypatch.setattr(fit, 'shape_test', lambda fr: {})
    monkeypatch.setattr(fit, 'shape_check', lambda sh, cal: Check('shape.radius_ratio', PASS, 20))
    monkeypatch.setattr(pixels, 'run', lambda *a, **k: (Check('pixel.host', PASS, 0), Check('pixel.centroid', INFO, 0), None))
    from transit import aperture
    monkeypatch.setattr(aperture, 'run', lambda *a, **k: (Check('pixel.aperture_growth', INFO, 0),
                                                           Check('pixel.aperture_neighbour', INFO, 0), None))
    monkeypatch.setattr(vetters, 'leo', lambda *a, **k: Check('vet.leo', PASS, None))
    monkeypatch.setattr(known, 'ffi_tces', lambda tics: {int(tics[0]): _row()})

    def tri(*a, **k):
        calls.append((a, k))
        return Check('fpp.triceratops', INFO, 0.2, '', 'stub')
    monkeypatch.setattr(vetters, 'triceratops', tri)
    return L, calls


def test_old_calibration_runs_exactly_as_before(monkeypatch):
    L, calls = _stub(monkeypatch)
    checks, _ = pipeline.deep_periodic(1, VREC, V3, L=L, st={})
    names = [c.test for c in checks]
    assert 'known.ffi_tce' not in names and 'stellar.density_eccentric' not in names
    (a, k), = calls
    # DIPLO 0.7 also passes guard= (the placeholder-answer guard, switched on by a `degenerate` key): an old
    # calibration file has none, so it must arrive as None and change nothing
    assert set(k) - {'guard'} == {'validate_below'} and k.get('guard') is None
    assert a[5] == VREC['P'] and a[6] == VREC['depth']


def test_new_calibration_adds_the_checks_and_ties_the_score_to_the_fit(monkeypatch):
    L, calls = _stub(monkeypatch)
    checks, _ = pipeline.deep_periodic(1, VREC, NEW, L=L, st={})
    by = {c.test: c for c in checks}
    assert by['known.ffi_tce'].outcome == INFO and by['known.ffi_tce'].extra['flag'] is False   # 11.7 d report, 3 d signal
    assert by['stellar.density_eccentric'].outcome == INFO
    (a, k), = calls
    assert a[5] == 3.0002 and a[6] == pytest.approx(0.05 ** 2)          # the fit's period and depth, not the vetting record's
    assert k['n_runs'] == 20 and k['nfpp_below'] == 0.001 and k['exptime'] == pytest.approx(600 / 86400.)
    assert k['inputs']['source'].startswith('final fit')
    # information-only checks cannot change the verdict
    assert pipeline.overall(checks, NEW)[0] == pipeline.overall([c for c in checks if c.test not in
                                                                 ('known.ffi_tce', 'stellar.density_eccentric')], NEW)[0]


def test_v5_changes_no_verdict_rule():
    cal = os.path.join(os.path.dirname(__file__), '..', 'calibration')
    v4 = yaml.safe_load(open(os.path.join(cal, 'deep_tests_v4.yaml')))
    v5 = yaml.safe_load(open(os.path.join(cal, 'deep_tests_v5.yaml')))
    changed = {k for k in set(v4) | set(v5) if v4.get(k) != v5.get(k)}
    assert changed == {'version', 'changes_from_v3', 'changes_from_v4', 'triceratops', 'eccentricity', 'ffi_tce'}
    assert v5['triceratops']['validate_below'] == v4['triceratops']['validate_below']      # not loosened
    assert v5['triceratops']['nfpp_below'] == 0.001 and v5['triceratops']['n_runs'] >= 20
    for new in ('known.ffi_tce', 'stellar.density_eccentric'):                                # information only
        assert new not in v5['kill_tests'] and new not in v5['rule_out_tests']


def test_gaia_shim_hands_the_tool_a_table(monkeypatch):
    """The Heidelberg shim must return a table for the field-star query. It used to raise on lccache's DataFrame,
    the tool swallowed the error, and every score was computed without the six background-star scenarios."""
    pytest.importorskip('pytransit'); aqg = pytest.importorskip('astroquery.gaia')
    import pandas as pd
    monkeypatch.setattr(aqg, 'Gaia', aqg.Gaia)                     # restore whatever was there afterwards
    if getattr(aqg.Gaia, '_heidelberg_shim', False):
        monkeypatch.setattr(aqg, 'Gaia', object())
    monkeypatch.setattr(vetters._data.lc, '_tap_csv', lambda url, adql: pd.DataFrame(dict(phot_g_mean_mag=[12.0, 15.5])))
    vetters._patch_triceratops()
    tbl = aqg.Gaia.launch_job('SELECT 1').get_results()
    assert len(tbl) == 2 and float(tbl['phot_g_mean_mag'][1]) == 15.5
