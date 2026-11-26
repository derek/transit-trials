"""Catalogue cross-match and data access: unavailable lists/archives are unmeasured, never 'new'."""
import math
import numpy as np
import pandas as pd
import pytest
import gates
from transit import known, data, pipeline

CAL3 = None


def test_tce_epoch_match():
    assert known.tce_transit_near([(10.0, 1000.0)], 1100.2) is True
    assert known.tce_transit_near([(10.0, 1000.0)], 1105.0) is False
    assert known.tce_transit_near(None, 1105.0) is None


def test_period_ratio_up_to_10():
    cal = gates.load('periodic_gates', 2)
    assert gates.period_match(8.499, [1.6998], cal)            # 5x (TOI 409.01, run 3)
    assert gates.period_match(1.6998 * 7 / 3, [1.6998], cal)   # 7/3
    assert not gates.period_match(8.71, [1.6998], cal)


def test_lists_unavailable_give_none(monkeypatch):
    monkeypatch.setitem(known._CACHE, 'lists', (None, None, None))
    k = known.for_star(123)
    assert k['known_periods'] is None and k['tce_periods'] is None and k['host'] is None
    assert k['fetched'] == {'toi': 'UNAVAILABLE', 'ctoi': 'UNAVAILABLE', 'tce': 'UNAVAILABLE'}


def test_star_in_lists(monkeypatch):
    toi = pd.DataFrame({'TIC ID': [5], 'TOI': [101.01], 'Period (days)': [3.3]}); toi.attrs['fetched_utc'] = 'x'
    ctoi = pd.DataFrame({'TIC ID': [6], 'CTOI': [6.01], 'Period (days)': [7.0]}); ctoi.attrs['fetched_utc'] = 'x'
    tce = pd.DataFrame({'ticid': [5], 'tce_period': [6.6], 'tce_time0bt': [1000.], 'tce_dicco_msky': [1.0]}); tce.attrs['fetched_utc'] = 'x'
    monkeypatch.setitem(known._CACHE, 'lists', (toi, ctoi, tce))
    k = known.for_star(5)
    assert k['host'] and k['known_periods'] == [3.3] and k['tce_periods'] == [6.6]
    assert known.for_star(7)['host'] is False


def test_archive_outage_is_unavailable(monkeypatch):
    def boom(*a, **k):
        raise data.lc.FetchError('MAST 503')
    monkeypatch.setattr(data.lc, 'lightcurve', boom)
    with pytest.raises(data.Unavailable):
        data.load(1)
    rec = pipeline.search_star(1)
    assert 'error' in rec and rec['error'].startswith('unavailable')
    out = pipeline.triage_star(rec, gates.load('periodic_gates', 2))
    assert out[0]['verdict'] == 'UNMEASURED'


def test_all_flagged_light_curve_is_unavailable():
    class D(dict):
        meta = {'per_sector': {}}
    n = 100
    d = D(time=np.arange(n, dtype=float), sector=np.ones(n), pdcsap_flux=np.ones(n), pdcsap_flux_err=np.ones(n),
          quality=np.ones(n), sap_bkg=np.ones(n), mom_centr1=np.ones(n), mom_centr2=np.ones(n))
    with pytest.raises(data.Unavailable):
        data.from_bundle(d)
