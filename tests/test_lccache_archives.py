"""lccache look-ups of other archives (Pan-STARRS cones, Kepler/K2 file lists): offline parsing checks. An outage must raise, never return empty."""
import importlib.util, os

import pytest

PATH = importlib.util.find_spec('lccache').origin   # the installed DIPLO copy
spec = importlib.util.spec_from_file_location('lccache_ps1_test', PATH)
lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)

CSV = (b"objID,raMean,decMean,nDetections,qualityFlag,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag\n"
       b"2,280.0067,10.0017,16,52,-999.0,21.6,21.5,20.4,20.1\n"
       b"1,280.0001,10.0001,40,52,15.1,14.6,14.4,14.3,14.2\n")


class FakeStore:
    def get(self, key):
        return None

    def put_many(self, d, flush=False):
        self.saved = d


def test_parses_sorts_and_blanks_missing_magnitudes(monkeypatch):
    monkeypatch.setattr(lc, '_http', lambda url, **k: CSV)
    monkeypatch.setattr(lc, '_store', lambda kind: FakeStore())
    monkeypatch.setattr(lc, '_legacy_read', lambda p: None)
    df = lc.ps1_cone(ra=280.0, dec=10.0, radius_arcsec=42)
    assert list(df.objID) == [1, 2]                       # nearest first
    assert df.sep.iloc[0] < 1 and 20 < df.sep.iloc[1] < 30
    assert df.gMeanPSFMag.isna().iloc[1]                   # -999 means "no measurement", not a magnitude


def test_error_page_raises(monkeypatch):
    monkeypatch.setattr(lc, '_http', lambda url, **k: b'{"error": "timeout"}')
    monkeypatch.setattr(lc, '_store', lambda kind: FakeStore())
    monkeypatch.setattr(lc, '_legacy_read', lambda p: None)
    with pytest.raises(lc.FetchError):
        lc.ps1_cone(ra=280.0, dec=10.0, radius_arcsec=42)


def test_kepler_products_finds_kepler_quarters_and_k2_campaigns(monkeypatch):
    import json
    cone = {"status": "COMPLETE", "data": [
        {"obs_collection": "Kepler", "obs_id": "kplr011904151_lc_Q111111110111011101"},
        {"obs_collection": "Kepler", "obs_id": "kplr011904151_sc_Q001313330333033302"},     # short cadence: skipped
        {"obs_collection": "K2", "obs_id": "ktwo201912552-c01_lc"},
        {"obs_collection": "K2", "obs_id": "polar201912552-c01_lc"}]}                       # HLSP: skipped
    page = b'<a href="kplr011904151-2009131105131_llc.fits">x</a> kplr011904151-2009166043257_llc.fits'

    def http(url, **k):
        return json.dumps(cone).encode() if 'invoke' in url else page
    monkeypatch.setattr(lc, '_http', http)
    monkeypatch.setattr(lc, '_store', lambda kind: FakeStore())
    monkeypatch.setattr(lc, '_coords', lambda tic: (285.68, 50.24))
    p = lc.kepler_products(377780790)
    assert [x['mission'] for x in p] == ['Kepler', 'Kepler', 'K2']
    assert p[0]['url'].endswith('/0119/011904151/kplr011904151-2009131105131_llc.fits')
    assert p[2]['url'] == ('https://archive.stsci.edu/missions/k2/lightcurves/c1/201900000/12000/'
                           'ktwo201912552-c01_llc.fits')


def test_kepler_products_outage_raises(monkeypatch):
    monkeypatch.setattr(lc, '_http', lambda url, **k: b'{"status": "ERROR", "msg": "timeout"}')
    monkeypatch.setattr(lc, '_store', lambda kind: FakeStore())
    monkeypatch.setattr(lc, '_coords', lambda tic: (285.68, 50.24))
    with pytest.raises(lc.FetchError):
        lc.kepler_products(1)
