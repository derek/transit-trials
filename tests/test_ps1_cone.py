"""lccache.ps1_cone (Pan-STARRS DR2 via MAST): offline parsing checks. An outage must raise, never return empty."""
import importlib.util, os

import pytest

PATH = os.path.join(os.path.dirname(__file__), '..', 'tools', 'lccache.py')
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
