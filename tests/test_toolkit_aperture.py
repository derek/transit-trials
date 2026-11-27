"""Aperture-size test (tools/transit/aperture.py): goes red on a dip planted off the target, passes on the
target, and is unmeasured (never a pass) on weak, blank or missing input."""
import os
import numpy as np
import pandas as pd
import yaml
from astropy.io import fits

from transit import aperture, pixels, pipeline
from transit.outcome import PASS, FAIL, UNMEASURED, Check
from test_toolkit_deep import make_cutout, gaia_rows, EPH, ST, RA0, DE0

CAL = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), '..', 'calibration', 'deep_tests_v3.yaml')))


def _run(tmp_path, monkeypatch, offset, depth, **kw):
    cut, sky = make_cutout(tmp_path / 'c.fits', offset, depth, **kw)
    sky = sky or (RA0 + 0.012, DE0 + 0.008)
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(sky)))
    return aperture.run(1, EPH, depth, ST, CAL, cutouts=cut)


def test_dip_on_target_passes(tmp_path, monkeypatch):
    a, n, d = _run(tmp_path, monkeypatch, (0, 0), 0.004)
    assert a.outcome == PASS and a.value > 0.7, (a, d)
    # the synthetic star is an exact Gaussian, so with no widening the planted dip must match the real one
    exact = dict(CAL, aperture=dict(CAL['aperture'], psf_sigma_scale=1.0))
    a, n, d = aperture.run(1, EPH, 0.004, ST, exact, cutouts={40: str(tmp_path / 'c.fits')})
    assert abs(a.value - 1) < 0.2 and abs(d['concentration'] - d['concentration_on_target']) < 0.04, (a.value, d)


def test_dip_one_pixel_away_fails(tmp_path, monkeypatch):
    # go-red: the dimming star is 1.2 px from the target and as bright as it
    a, n, d = _run(tmp_path, monkeypatch, (1.2, 0.0), 0.004, amps=(3000, 3000))
    assert a.outcome == FAIL and a.value < CAL['aperture']['score_cut'], (a, d)


def test_dip_two_pixels_away_is_never_a_pass(tmp_path, monkeypatch):
    a, n, d = _run(tmp_path, monkeypatch, (2.0, 0.5), 0.004, amps=(3000, 3000))
    assert a.outcome in (FAIL, UNMEASURED), a


def test_neighbour_circle_finds_the_dimming_star(tmp_path, monkeypatch):
    # dip on a neighbour 2.7 px away: the circle centred on it holds the missing light, so it is not excluded;
    # with the dip on the target the same neighbour is excluded
    cut, sky = make_cutout(tmp_path / 'n.fits', (2.4, 1.3), 0.004, amps=(3000, 3000))
    rows = gaia_rows(sky); rows[1]['sep_arcsec'] = 57.0; rows[1]['phot_g_mean_mag'] = 12.0
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(rows))
    a, n, d = aperture.run(1, EPH, 0.004, ST, CAL, cutouts=cut)
    assert a.outcome == FAIL and not d['neighbours'][0]['excluded'], (a, d.get('neighbours'))
    cut, _ = make_cutout(tmp_path / 't.fits', (2.4, 1.3), 0.004, amps=(3000, 3000), host='target')
    a, n, d = aperture.run(1, EPH, 0.004, ST, CAL, cutouts=cut)
    assert a.outcome == PASS and d['neighbours'] and d['neighbours'][0]['excluded'], (a, d.get('neighbours'))


def test_too_weak_is_unmeasured(tmp_path, monkeypatch):
    a, n, d = _run(tmp_path, monkeypatch, (0, 0), 0.00002)
    assert a.outcome == UNMEASURED


def test_blank_cutout_is_unmeasured_and_listed(tmp_path, monkeypatch):
    cut, _ = make_cutout(tmp_path / 'b.fits', (0, 0), 0.004)
    path = list(cut.values())[0]
    with fits.open(path, mode='update') as h:
        h[1].data['FLUX'][:] = 0.0
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(None)))
    a, n, d = aperture.run(1, EPH, 0.004, ST, CAL, cutouts=cut)
    assert a.outcome == UNMEASURED and d['sectors_blank'] == [40]


def test_missing_inputs_are_unmeasured(monkeypatch):
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(None)))
    assert aperture.run(1, EPH, 0.004, ST, CAL, cutouts={})[0].outcome == UNMEASURED
    assert aperture.run(1, EPH, 0.004, dict(gaia=None), CAL)[0].outcome == UNMEASURED

    def boom(*a, **k):
        raise pixels._data.lc.FetchError('TESScut timeout')
    monkeypatch.setattr(pixels._data.lc, 'tesscut', boom)
    assert aperture.run(1, EPH, 0.004, ST, CAL)[0].outcome == UNMEASURED


def test_real_transit_does_not_leak_into_transit_free_times(tmp_path, monkeypatch):
    # short period: the transit-free phases sit close to real transits, which must be cut out first
    eph = dict(kind='periodic', P=1.1, t0=2000.3, dur=0.12)
    cut, _ = make_cutout(tmp_path / 's.fits', (0, 0), 0.01, P=1.1)
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(None)))
    a, n, d = aperture.run(1, eph, 0.01, ST, CAL, cutouts=cut)
    assert max(abs(r['outer']) for r in d['null']) < 0.2 * d['missing_outer'], d['null']


def test_it_is_recorded_but_cannot_change_a_verdict():
    # deep_tests_v3: the aperture test is shown, not judged (calibration could not decide for most stars)
    assert aperture.TEST in CAL['record_only_tests'] and aperture.TEST not in CAL['kill_tests']
    ok = [Check(t, PASS) for t in CAL['kill_tests']]
    for outcome in (PASS, UNMEASURED, FAIL):
        assert pipeline.overall(ok + [Check(aperture.TEST, outcome)], CAL)[0] == 'pass'
    # and a real kill test still decides with it present
    assert pipeline.overall([Check(t, FAIL) for t in CAL['kill_tests']] + [Check(aperture.TEST, PASS)], CAL)[0] == 'fail'


def test_recorded_result_is_shown_as_info_so_reports_do_not_call_it_ruled_out(tmp_path):
    from transit import report
    for outcome in (PASS, UNMEASURED, FAIL):
        c = pipeline.record_only(Check(aperture.TEST, outcome, 0.1, 'cut', 'why'), CAL)
        assert c.outcome == 'info' and c.extra['recorded_outcome'] == outcome and 'Recorded only' in c.reason
    kill = Check('pixel.host', FAIL, 1.0, '', 'on a neighbour')
    assert pipeline.record_only(kill, CAL) is kill                     # a real kill test is untouched
    would_fail = pipeline.record_only(Check(aperture.TEST, FAIL, -1.0, 'cut', 'off target'), CAL)
    report.write_case(str(tmp_path), 1, dict(title='t', plain='p', numbers=[]), [Check('pixel.host', PASS, 20.0), would_fail], {'TOI list': 'now'})
    text = open(tmp_path / 'REPORT.md').read()
    assert 'Ruled out' not in text and 'Result: fail' in text


def test_combine_drops_one_wild_sector():
    v = [(1.0, 0.1)] * 6 + [(250.0, 0.1)]
    assert abs(aperture.combine(v, 6)[0] - 1.0) < 1e-9 and aperture.combine(v, 6)[1] == 6
    assert aperture.combine([None, (np.nan, 1.0)], 6) is None


def test_score_near_the_cut_is_unmeasured_not_a_pass(tmp_path, monkeypatch):
    # demanding an impossible margin leaves a clean on-target dip undecided: undecided is unmeasured
    cut, _ = make_cutout(tmp_path / 'u.fits', (0, 0), 0.004)
    monkeypatch.setattr(pixels._data.lc, 'gaia_cone', lambda *a, **k: pd.DataFrame(gaia_rows(None)))
    strict = dict(CAL, aperture=dict(CAL['aperture'], decide_sigma=1e6))
    a, n, d = aperture.run(1, EPH, 0.004, ST, strict, cutouts=cut)
    assert a.outcome == UNMEASURED and a.value > 0.7
