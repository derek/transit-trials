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
    monkeypatch.setitem(known._CACHE, 'extra', {'t16': None, 'nasa_ps': None})
    k = known.for_star(123)
    assert k['known_periods'] is None and k['tce_periods'] is None and k['host'] is None
    assert k['fetched'] == {'toi': 'UNAVAILABLE', 'ctoi': 'UNAVAILABLE', 'tce': 'UNAVAILABLE', 't16': 'UNAVAILABLE',
                          'nasa_ps': 'UNAVAILABLE'}


def test_star_in_lists(monkeypatch):
    toi = pd.DataFrame({'TIC ID': [5], 'TOI': [101.01], 'Period (days)': [3.3]}); toi.attrs['fetched_utc'] = 'x'
    ctoi = pd.DataFrame({'TIC ID': [6], 'CTOI': [6.01], 'Period (days)': [7.0]}); ctoi.attrs['fetched_utc'] = 'x'
    tce = pd.DataFrame({'ticid': [5], 'tce_period': [6.6], 'tce_time0bt': [1000.], 'tce_dicco_msky': [1.0]}); tce.attrs['fetched_utc'] = 'x'
    monkeypatch.setitem(known._CACHE, 'lists', (toi, ctoi, tce))
    monkeypatch.setitem(known._CACHE, 'extra', {'t16': _extra([])})
    k = known.for_star(5)
    assert k['host'] and k['known_periods'] == [3.3] and k['tce_periods'] == [6.6]
    assert known.for_star(7)['host'] is False


def _extra(rows, fetched='2026-11-26T00:00:00Z'):
    """An EXTRA_LISTS-shaped table: rows of (tic, period or nan, t0, label)."""
    df = pd.DataFrame(rows, columns=['tic', 'period', 't0', 'label'])
    df.attrs['fetched_utc'] = fetched
    return df


def _lists(monkeypatch, extra):
    toi = pd.DataFrame({'TIC ID': [5], 'TOI': [101.01], 'Period (days)': [3.3]}); toi.attrs['fetched_utc'] = 'x'
    ctoi = pd.DataFrame({'TIC ID': [6], 'CTOI': [6.01], 'Period (days)': [7.0]}); ctoi.attrs['fetched_utc'] = 'x'
    tce = pd.DataFrame({'ticid': [5], 'tce_period': [6.6], 'tce_time0bt': [1000.], 'tce_dicco_msky': [1.0]}); tce.attrs['fetched_utc'] = 'x'
    monkeypatch.setitem(known._CACHE, 'lists', (toi, ctoi, tce))
    monkeypatch.setitem(known._CACHE, 'extra', extra)


def test_t16_candidate_counts_as_known(monkeypatch):
    """Go red: a star that is only in the T16 catalogue is known, at every period ratio up to 10."""
    _lists(monkeypatch, {'t16': _extra([(384482338, 3.6725, 1546.444, 'T16 Roth+2026 P=3.6725'),
                                        (144218534, float('nan'), 1334.534, 'T16 Roth+2026 single dip t=1334.53')])})
    k = known.for_star(384482338)
    assert k['host'] is True and k['known_periods'] == [3.6725] and k['names'] == ['T16 Roth+2026 P=3.6725']
    assert k['fetched']['t16'] == '2026-11-26T00:00:00Z'
    cal = gates.load('periodic_gates', 2)
    assert gates.period_match(3.6725 * 4, k['known_periods'], cal)          # found at 4x the T16 period
    s = known.for_star(144218534)                                          # T16 single dip: a known host
    assert s['host'] is True and s['known_periods'] == []
    assert known.for_star(5)['known_periods'] == [3.3]                     # TOI stars unchanged
    assert known.for_star(7)['host'] is False


def test_t16_unavailable_is_unmeasured(monkeypatch):
    """Fail closed: a missing extra list never lets a star through as new."""
    _lists(monkeypatch, {'t16': None})
    k = known.for_star(7)
    assert k['known_periods'] is None and k['host'] is None and k['fetched']['t16'] == 'UNAVAILABLE'


def test_extra_loader_failure_gives_none(monkeypatch):
    def boom():
        raise data.lc.FetchError('Dataverse 503')
    monkeypatch.setattr(known, 'EXTRA_LISTS', [('t16', boom)])
    monkeypatch.delitem(known._CACHE, 'extra', raising=False)
    assert known.extra_lists() == {'t16': None}


def test_t16_loader_shape(monkeypatch, tmp_path):
    """load_t16 turns the two Dataverse tables into the EXTRA_LISTS shape, from a planted download."""
    per = 'GAIAID\tTICID\tP_med\tTc_med\n' + ''.join('%d\t%d\t3.5\t1330.0\n' % (i, 1000 + i) for i in range(150))
    sgl = 'GAIAID\tTICID\tTc\tDepth\n' + ''.join('%d\t%d\t1334.5\t0.01\n' % (i, 5000 + i) for i in range(120))
    monkeypatch.setattr(data.lc, '_p', lambda *parts: str(tmp_path.joinpath(*parts)))
    monkeypatch.setattr(data.lc, '_http', lambda url, **k: (per if url.endswith(str(known.T16_FILES['periodic'])) else sgl).encode())
    df = known.load_t16()
    assert len(df) == 270 and list(df.columns) == ['tic', 'period', 't0', 'label']
    assert df['tic'].iloc[0] == 1000 and df['period'].iloc[0] == 3.5 and math.isnan(df['period'].iloc[-1])
    assert df.attrs['fetched_utc']
    monkeypatch.setattr(data.lc, '_http', lambda url, **k: b'GAIAID\tTICID\n1\t2\n')   # a broken download
    for f in tmp_path.joinpath('lists', 't16_roth2026').iterdir():
        f.unlink()
    with pytest.raises(ValueError):
        known.load_t16()


def _nasa_raw(n, tic='TIC 1000'):
    df = pd.DataFrame({'tic_id': [tic] * n, 'hostname': ['Kepler-1'] * n, 'pl_orbper': [3.5] * n,
                       'pl_tranmid': [2458330.0] * n, 'disc_facility': ['Kepler'] * n})
    df.attrs['fetched_utc'] = '2026-11-26T21:00:00Z'
    return df


def test_nasa_ps_loader_shape(monkeypatch):
    """load_nasa_ps: TIC prefix stripped, rows without a TIC dropped, t0 in BTJD, fetched date kept."""
    raw = pd.concat([_nasa_raw(4100), _nasa_raw(5, tic=None)], ignore_index=True)
    raw.attrs['fetched_utc'] = '2026-11-26T21:00:00Z'
    monkeypatch.setattr(data.lc, '_dated_list', lambda *a, **k: raw)
    df = known.load_nasa_ps()
    assert len(df) == 4100 and df['tic'].iloc[0] == 1000 and df['t0'].iloc[0] == pytest.approx(1330.0)
    assert df['label'].iloc[0] == 'NASA confirmed planet of Kepler-1 P=3.5' and df.attrs['fetched_utc']


@pytest.mark.parametrize('raw', [_nasa_raw(50), _nasa_raw(4100).drop(columns=['pl_orbper'])])
def test_nasa_ps_broken_download_raises(monkeypatch, raw):
    """Go red: a short or malformed list is refused (-> unmeasured), never read as 'no planets'."""
    monkeypatch.setattr(data.lc, '_dated_list', lambda *a, **k: raw)
    with pytest.raises(ValueError):
        known.load_nasa_ps()


def test_nasa_planet_counts_as_known(monkeypatch):
    """Go red: a confirmed planet on a star that is not a TOI host is known."""
    _lists(monkeypatch, {'t16': _extra([]), 'nasa_ps': _extra([(273132699, 24.664551, -1977.98, 'NASA confirmed planet of Kepler-257 P=24.665')])})
    k = known.for_star(273132699)
    assert k['host'] is True and k['known_periods'] == [24.664551] and k['fetched']['nasa_ps']
    _lists(monkeypatch, {'t16': _extra([]), 'nasa_ps': None})
    assert known.for_star(273132699)['known_periods'] is None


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
