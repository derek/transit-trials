"""Gaia DR3 second opinion on the star (tools/transit/star_params.py, calibration/star_params_v1.yaml).
Each flag goes red once on purpose; missing data is 'not measured'; outcome is always 'info'. Offline."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import star_params as sp  # noqa: E402

ST = dict(teff=5700.0, gaia=dict(source_id=123))
SM = dict(R=1.00, R_e=0.03)
AP = dict(radius_flame=1.02, radius_flame_lower=0.99, radius_flame_upper=1.05, teff_gspphot=5650.0,
          teff_gspphot_lower=5600.0, teff_gspphot_upper=5700.0, teff_gspspec=5720.0, teff_gspspec_lower=5700.0,
          teff_gspspec_upper=5740.0, flags_gspspec='0' * 13 + '9' * 28)


def run(ap, st=ST, sm=SM):
    return {c.test: c for c in sp.run(st, sm, lookup=lambda sid, table: [ap] if ap is not None else [])}


def test_agreeing_star_not_flagged():
    out = run(dict(AP))
    assert set(out) == {'stellar.gaia_radius', 'stellar.gaia_teff'}
    assert all(c.outcome == 'info' and c.extra['flag'] is False for c in out.values())
    assert out['stellar.gaia_teff'].extra['source'] == 'GSP-Spec'


def test_radius_goes_red():
    c = run(dict(AP, radius_flame=1.6, radius_flame_lower=1.55, radius_flame_upper=1.65))['stellar.gaia_radius']
    assert c.extra['flag'] is True and c.outcome == 'info'


def test_small_difference_is_not_flagged_even_if_significant():
    c = run(dict(AP, radius_flame=1.08, radius_flame_lower=1.079, radius_flame_upper=1.081), sm=dict(R=1.0, R_e=0.001))
    assert c['stellar.gaia_radius'].extra['flag'] is False


def test_teff_goes_red_and_bad_gspspec_falls_back_to_gspphot():
    c = run(dict(AP, teff_gspspec=4800.0))['stellar.gaia_teff']
    assert c.extra['flag'] is True and c.extra['source'] == 'GSP-Spec'
    c = run(dict(AP, teff_gspspec=1300.0, flags_gspspec='0010' + '0' * 37))['stellar.gaia_teff']
    assert c.extra['source'] == 'GSP-Phot' and c.extra['flag'] is False


def test_missing_is_not_measured():
    assert all(c.extra['flag'] is None for c in run(None).values())
    assert all(c.extra['flag'] is None for c in sp.run(dict(teff=5000.0, gaia=None), SM))
    c = run(dict(AP, radius_flame=None))['stellar.gaia_radius']
    assert c.extra['flag'] is None
    c = run(dict(AP), sm=None)['stellar.gaia_radius']
    assert c.extra['flag'] is None


def test_archive_error_is_not_measured():
    def bad(sid, table):
        raise RuntimeError('TAP down')
    out = sp.run(ST, SM, lookup=bad)
    assert all(c.outcome == 'info' and c.extra['flag'] is None for c in out)
