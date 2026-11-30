"""LAMOST second opinion on the star (tools/transit/lamost.py, calibration/lamost_v1.yaml).
Each flag goes red once on purpose; missing data, southern stars and outages are 'not measured'. Offline."""
import os, sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import lamost  # noqa: E402
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location('lccache_repo', importlib.util.find_spec('lccache').origin)   # the installed DIPLO copy
lccache = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lccache)   # a fresh module, not the shared copy

ST = dict(teff=5700.0, gaia=dict(ra=280.0, dec=45.0))
SM = dict(M=1.0, M_e=0.05, R=1.0, R_e=0.03)                 # logg 4.44
SPEC = dict(_r=0.3, ObsID=1, snrg=80.0, Teff=5750.0, e_Teff=40.0, logg=4.40, e_logg=0.06, HRV=-12.0, e_HRV=4.0)


def run(rows, st=ST, sm=SM):
    return {c.test: c for c in lamost.run(st, sm, cone=lambda **k: pd.DataFrame(rows))}


def test_agreeing_star_not_flagged():
    out = run([SPEC, dict(SPEC, ObsID=2, HRV=-8.0)])
    assert set(out) == set(lamost.TESTS)
    assert all(c.outcome == 'info' and c.extra['flag'] is False for c in out.values())


def test_teff_goes_red():
    assert run([dict(SPEC, Teff=4900.0)])['stellar.lamost_teff'].extra['flag'] is True


def test_logg_goes_red_for_a_bigger_star():
    c = run([dict(SPEC, logg=3.7)])['stellar.lamost_logg']
    assert c.extra['flag'] is True and 'bigger star' in c.reason


def test_rv_goes_red_and_needs_two_spectra():
    out = run([SPEC, dict(SPEC, ObsID=2, HRV=40.0)])
    assert out['stellar.lamost_rv'].extra['flag'] is True
    assert run([SPEC])['stellar.lamost_rv'].extra['flag'] is None


def test_low_snr_south_missing_and_outage_are_not_measured():
    assert all(c.extra['flag'] is None for c in run([dict(SPEC, snrg=5.0)]).values())
    assert all(c.extra['flag'] is None for c in run([]).values())
    south = dict(ST, gaia=dict(ra=10.0, dec=-60.0))
    assert all(c.extra['flag'] is None for c in lamost.run(south, SM, cone=lambda **k: 1 / 0))
    def down(**k):
        raise lccache.FetchError('VizieR down')
    out = lamost.run(ST, SM, cone=down)
    assert all(c.outcome == 'info' and c.extra['flag'] is None for c in out)
    assert run([SPEC], sm=None)['stellar.lamost_logg'].extra['flag'] is None


def test_vizier_tsv_parser():
    b = ('#comment\n_r\tObsID\tsnrg\tTeff\n arcsec\t \t \tK\n---\t---\t---\t---\n 0.12\t 457\t  33.9\t6323.3\n'
         ).encode()
    df = lccache._vizier_tsv(b)
    assert list(df.columns) == ['_r', 'ObsID', 'snrg', 'Teff'] and df['Teff'].iloc[0] == 6323.3
    empty = lccache._vizier_tsv(b'#nothing\n', ['_r', 'Teff'])
    assert len(empty) == 0 and list(empty.columns) == ['_r', 'Teff']
