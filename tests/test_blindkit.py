"""Blind-test kit (tools/blindkit.py): the reader must refuse what a blind test may not see (each refusal is a go-red
test: it fails the day the allow-list is loosened), sealing must catch a changed file, scoring follows its fixed rule."""
import gzip, io, json, os
import pytest
import blindkit as bk


# ---- the reader refuses -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize('table', ['gaia_exoplanet_candidates', 'GaiaExoplanetCandidates', 'bh_two_body_orbit',
                                   'Performance_verification/BhTwoBodyOrbit', 'vari_compact_companion', 'nss_vim_fl', 'gaia_source'])
def test_tables_that_leak_or_are_off_list_are_refused(table):
    with pytest.raises(bk.Blocked):
        bk.check_table(table)


@pytest.mark.parametrize('table', sorted(bk.DR4_ALLOWED))
def test_allowed_tables_pass(table):
    assert bk.check_table(table) == table


@pytest.mark.parametrize('url', [
    bk.CDN + 'gdr4/Performance_verification/GaiaExoplanetCandidates/_data_file_sizes.txt',
    bk.CDN + 'gdr4/Performance_verification/BhTwoBodyOrbit/x.parquet',
    bk.CDN + 'gdr4/Variability/VariCompactCompanion/x.parquet',
    'https://simbad.cds.unistra.fr/simbad/sim-id?Ident=HD+1',
    'https://cosmos.esa.int/web/gaia/dr4-exoplanets',
    bk.DATALINK + '?RETRIEVAL_TYPE=MCMC_GSPPHOT&ID=Gaia+DR4+1',
    bk.HEASARC_CONE + '?table=simbad&RA=1&DEC=1&SR=1',
])
def test_urls_off_the_allow_list_are_refused(url):
    with pytest.raises(bk.Blocked):
        bk.guard_url(url)


@pytest.mark.parametrize('url', [
    bk.CDN + 'gdr4/Non-single_stars/NssTwoBodyOrbit/_data_file_sizes.txt',
    bk.CDN + 'gdr4/Non-single_stars/NssMultipleOrbits/_data_file_sizes.txt',
    bk.CDN + 'gdr3/gaia_source/_MD5SUM.txt',
    bk.DATALINK + '?RETRIEVAL_TYPE=EPOCH_ASTROMETRY&ID=Gaia+DR4+1',
    bk.HEASARC_CONE + '?table=hipparcos&RA=1&DEC=1&SR=1',
])
def test_urls_on_the_allow_list_pass(url):
    assert bk.guard_url(url) == url


def test_the_http_helper_cannot_be_used_to_get_round_the_guard():
    with pytest.raises(bk.Blocked):
        bk._get(bk.CDN + 'gdr4/Performance_verification/GaiaExoplanetCandidates/x.parquet')


# ---- names and spectral types come out ---------------------------------------------------------------------------------
def test_strip_identifiers_removes_names_hd_and_spectral_type():
    rows = [{'hip_number': 72, 'hd_number': 1234, 'sptype': 'G3/G5V', 'vmag': 8.9, 'plx': 11.4, 'note': 'see HD 1234'}]
    out, dropped = bk.strip_identifiers(rows)
    assert out == [{'vmag': 8.9, 'plx': 11.4}]
    assert set(dropped) == {'hip_number', 'hd_number', 'sptype', 'note'}


def test_strip_identifiers_keeps_measurements_and_can_drop_source_id():
    rows = [{'source_id': 5, 'designation': 'Gaia DR3 5', 'parallax': 1.0, 'ruwe': 1.1, 'phot_g_mean_mag': 9.0}]
    out, _ = bk.strip_identifiers(rows)
    assert set(out[0]) == {'source_id', 'parallax', 'ruwe', 'phot_g_mean_mag'}
    out, _ = bk.strip_identifiers(rows, drop_source_id=True)
    assert set(out[0]) == {'parallax', 'ruwe', 'phot_g_mean_mag'}


def test_scan_csv_gz_finds_only_wanted_rows():
    raw = 'solution_id,designation,source_id,ra\n1,"Gaia DR3 7",7,1.5\n1,"Gaia DR3 9",9,2.5\n'
    rows = bk.scan_csv_gz(io.BytesIO(gzip.compress(raw.encode())), [9])
    assert rows == [{'solution_id': '1', 'designation': 'Gaia DR3 9', 'source_id': '9', 'ra': '2.5'}]


def test_votable_rows():
    xml = (b'<VOTABLE xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE><FIELD name="a"/><FIELD name="b"/>'
           b'<DATA><TABLEDATA><TR><TD>1</TD><TD>x</TD></TR></TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>')
    assert bk.votable_rows(xml) == [{'a': '1', 'b': 'x'}]


# ---- sealing ----------------------------------------------------------------------------------------------------------
def test_seal_then_verify_then_tamper(tmp_path):
    f = tmp_path / 'STAGE1.md'
    f.write_text('prediction one')
    reg = str(tmp_path / 'SEALS.csv')
    row = bk.seal(str(f), 'demo', seals=reg)
    assert len(row['sha256']) == 64
    assert bk.verify(str(f), reg)[0]
    f.write_text('prediction one, edited afterwards')
    ok, msg = bk.verify(str(f), reg)
    assert not ok and 'CHANGED' in msg


def test_a_file_cannot_be_sealed_twice_for_the_same_test(tmp_path):
    f = tmp_path / 'STAGE1.md'
    f.write_text('x')
    reg = str(tmp_path / 'SEALS.csv')
    bk.seal(str(f), 'demo', seals=reg)
    with pytest.raises(ValueError):
        bk.seal(str(f), 'demo', seals=reg)


def test_unsealed_file_does_not_verify(tmp_path):
    f = tmp_path / 'STAGE1.md'
    f.write_text('x')
    assert not bk.verify(str(f), str(tmp_path / 'none.csv'))[0]


def test_every_registered_seal_that_is_checked_in_has_a_real_hash():
    for r in bk._read_seals():
        assert len(r['sha256']) == 64 and int(r['sha256'], 16) >= 0


def test_hashes_lists_every_file(tmp_path):
    (tmp_path / 'a').mkdir()
    (tmp_path / 'a' / 'x.txt').write_text('1')
    (tmp_path / 'y.txt').write_text('2')
    assert bk.write_hashes(str(tmp_path)) == 2
    text = (tmp_path / 'HASHES.txt').read_text()
    assert 'a/x.txt' in text and 'y.txt' in text and 'HASHES.txt' not in text
    assert bk.write_hashes(str(tmp_path)) == 2          # the list does not list itself on a second run


# ---- scoring rule -----------------------------------------------------------------------------------------------------
P = dict(id='P', kind='interval', lo=34.533, hi=34.555, p=0.8, dr4_column='nss_two_body_orbit.period')


@pytest.mark.parametrize('value,sigma,expected', [
    (34.5465, 0.0014, 'hit'),
    (34.533, 0.0, 'hit'),                 # edges are inside
    (34.529, 0.008, 'near'),              # outside, but within 1 sigma
    (34.529, 0.001, 'near'),              # outside by 0.004: within 10% of the edge? 0.004 < 3.45, yes
    (None, 0.1, 'unmeasured'),
    (float('nan'), 0.1, 'unmeasured'),
])
def test_interval_scoring(value, sigma, expected):
    assert bk.score_one(P, {'value': value, 'sigma': sigma}) == expected


def test_interval_miss_and_near_by_ten_percent():
    q = dict(P, lo=100.0, hi=200.0)
    assert bk.score_one(q, {'value': 95.0, 'sigma': 0.1}) == 'near'     # 5 from the edge, edge is 100: within 10%
    assert bk.score_one(q, {'value': 80.0, 'sigma': 0.1}) == 'miss'     # 20 away: 20%, and 200 sigma
    assert bk.score_one(q, {'value': 80.0, 'sigma': 25.0}) == 'near'    # but inside one sigma
    assert bk.score_one(q, None) == 'unmeasured'                        # no DR4 value is never a miss or a hit


def test_a_prediction_can_seal_a_tighter_near_fraction():
    q = dict(P, near_fraction=0.0001)
    assert bk.score_one(q, {'value': 34.529, 'sigma': 0.001}) == 'miss'       # 0.004 off: beyond 0.01% and beyond 1 sigma
    assert bk.score_one(q, {'value': 34.5305, 'sigma': 0.001}) == 'near'      # within 0.01%


def test_event_scoring():
    e = dict(id='E', kind='event', expected=True, p=0.4, dr4_column='nss_multiple_orbits.n_orbits')
    assert bk.score_one(e, {'value': True}) == 'hit'
    assert bk.score_one(e, {'value': False}) == 'miss'
    assert bk.score_one(e, {'value': None}) == 'unmeasured'


def test_predictions_without_a_dr4_column_or_a_probability_are_refused():
    bad = bk.validate_predictions([dict(P, dr4_column=''), dict(P, id='Q', p=1.0), dict(id='R', kind='interval', p=.5, dr4_column='x')])
    assert len(bad) == 3
    with pytest.raises(ValueError):
        bk.score([dict(P, dr4_column='')], {})


def test_brier_and_unmeasured_are_left_out():
    res = bk.score([dict(P, id='a', p=0.9), dict(P, id='b', p=0.9), dict(P, id='c', p=0.9)],
                   {'a': {'value': 34.54}, 'b': {'value': 99.0, 'sigma': 0.1}})          # c: no value
    assert [r['outcome'] for r in res] == ['hit', 'miss', 'unmeasured']
    b, n = bk.brier(res)
    assert n == 2 and b == pytest.approx((0.1 ** 2 + 0.9 ** 2) / 2)


def test_wilson_range_matches_known_values():
    lo, hi = bk.wilson(5, 10)
    assert lo == pytest.approx(0.237, abs=0.002) and hi == pytest.approx(0.763, abs=0.002)
    assert bk.wilson(0, 0) == (0.0, 1.0)


def test_calibration_log_round_trip(tmp_path):
    path = str(tmp_path / 'cal.csv')
    res = bk.score([dict(P, id='a', p=0.9)], {'a': {'value': 34.54}})
    bk.log_results('demo', res, date='2026-12-03', path=path)
    rows = bk.calibration_table(path)
    assert rows[2]['n'] == 1 and rows[2]['hit_rate'] == 1.0


def test_checked_in_calibration_log_reads():
    for r in bk.calibration_table():
        assert r['n'] >= 0


# ---- id look-ups and the second source for epoch data (5 Dec 2026 blind test) ------------------------------------------
_TAP = bk.GAIA_TAPS[0] + '?'


@pytest.mark.parametrize('query', [
    'SELECT * FROM gaiadr3.gaia_source WHERE source_id = 1',
    'SELECT dr2_source_id FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id = 1 UNION SELECT main_id FROM basic',
    'SELECT * FROM gaiadr4.gaia_exoplanet_candidates',
    'SELECT n.dr2_source_id FROM gaiadr3.dr2_neighbourhood AS n JOIN gaiadr3.gaia_source AS g ON 1=1 WHERE dr3_source_id = 1',
])
def test_the_archive_query_service_answers_only_the_id_lookup(query):
    import urllib.parse
    with pytest.raises(bk.Blocked):
        bk.guard_url(_TAP + urllib.parse.urlencode(dict(REQUEST='doQuery', QUERY=query)))


@pytest.mark.parametrize('tap', bk.GAIA_TAPS)
def test_the_id_lookup_passes_on_both_archive_copies(tap):
    import urllib.parse
    q = 'SELECT dr3_source_id,dr2_source_id,angular_distance,magnitude_difference FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id = 42'
    url = tap + '?' + urllib.parse.urlencode(dict(REQUEST='doQuery', QUERY=q))
    assert bk.guard_url(url) == url


def test_bulk_epoch_folder_is_allowed_but_no_other_golden_sample_folder():
    ok = bk.CDN + 'gdr4/Golden_sample/EpochAstrometryGoldenSample/_data_file_sizes.txt'
    assert bk.guard_url(ok) == ok
    with pytest.raises(bk.Blocked):
        bk.guard_url(bk.CDN + 'gdr4/Golden_sample/SomethingElse/_data_file_sizes.txt')
    with pytest.raises(bk.Blocked):                       # the epoch folder is not a table fetch-dr4 can be asked for
        bk.check_table('EpochAstrometryGoldenSample')
    assert set(bk.EPOCH_BULK) == {'EPOCH_ASTROMETRY'}      # photometry and RV have no second source: unmeasured


class _R:
    def __init__(self, content): self.content = content


def test_dr2_neighbourhood_reports_both_units_nearest_first_and_falls_through_copies(monkeypatch):
    calls = []

    def fake_get(url, **kw):
        bk.guard_url(url)
        calls.append(url)
        if url.startswith(bk.GAIA_TAPS[0]):
            return _R(b'<html>busy</html>')                 # an HTML page is a failure, never an answer
        return _R(b'dr3_source_id,dr2_source_id,angular_distance,magnitude_difference\n'
                  b'7,9001,1920.52,-3.36\n7,9000,1.30,0.0\n')
    monkeypatch.setattr(bk, '_get', fake_get)
    rows, tap = bk.dr2_neighbourhood(7)
    assert tap == bk.GAIA_TAPS[1] and len(calls) == 2
    assert [r['dr2_source_id'] for r in rows] == [9000, 9001]
    assert rows[1]['angular_distance_mas'] == pytest.approx(1920.52)
    assert rows[1]['angular_distance_arcsec'] == pytest.approx(1.92052)          # the 1.9 arcsec companion, not "far away"


def test_dr2_neighbourhood_with_every_copy_down_is_not_measured(monkeypatch):
    def down(url, **kw):
        raise IOError('HTTP 500')
    monkeypatch.setattr(bk, '_get', down)
    with pytest.raises(IOError, match='not measured'):
        bk.dr2_neighbourhood(7)


def test_fetch_prior_uses_the_cross_matched_dr2_id_not_the_dr3_id(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(bk, 'dr3_gaia_source', lambda i, log=None: [])
    monkeypatch.setattr(bk, 'dr3_nss_two_body', lambda i, log=None: [])
    monkeypatch.setattr(bk, 'dr2_neighbourhood', lambda i, log=None: ([{'dr2_source_id': 9000, 'angular_distance_mas': 1.3,
                                                                         'angular_distance_arcsec': 0.0013, 'magnitude_difference': 0.0}], 'x'))
    monkeypatch.setattr(bk, 'dr2_with_rv', lambda i, log=None: seen.setdefault('dr2', i) and [])
    bk._main(['fetch-prior', '7', '--out', str(tmp_path)])
    assert seen['dr2'] == 9000


def _epoch_run(monkeypatch, tmp_path, datalink_ok, bulk_rows, how='auto', rt='EPOCH_ASTROMETRY'):
    import pandas as pd

    def dl(*a, **k):
        if datalink_ok: return b'<VOTABLE/>'
        raise IOError('HTTP 500')
    monkeypatch.setattr(bk, 'datalink', dl)
    monkeypatch.setattr(bk, 'epoch_astrometry_bulk', lambda i, log=None: pd.DataFrame({'source_id': [i] * bulk_rows}))
    bk._fetch_epoch(5, rt, str(tmp_path), how, bk.Log(str(tmp_path)))
    return json.load(open(tmp_path / 'epoch_source.json'))[rt]


def test_epoch_data_from_datalink_records_datalink(monkeypatch, tmp_path):
    assert _epoch_run(monkeypatch, tmp_path, True, 3)['source'] == 'ESA DataLink'


def test_epoch_data_falls_back_to_bulk_and_says_so(monkeypatch, tmp_path):
    r = _epoch_run(monkeypatch, tmp_path, False, 3)
    assert r['source'].startswith('ESA bulk Parquet') and 'HTTP 500' in r['failures'][0]
    assert (tmp_path / 'dr4_epoch_astrometry_bulk.csv').exists()
    assert 'epoch_source' in (tmp_path / 'access_log.jsonl').read_text()


def test_epoch_data_with_both_sources_failing_is_not_measured(monkeypatch, tmp_path):
    assert _epoch_run(monkeypatch, tmp_path, False, 0)['source'] == 'NOT MEASURED'      # star not in the golden sample


def test_epoch_photometry_has_no_bulk_fallback(monkeypatch, tmp_path):
    assert _epoch_run(monkeypatch, tmp_path, False, 3, rt='EPOCH_PHOTOMETRY')['source'] == 'NOT MEASURED'


def test_datalink_asks_for_the_data_structure_esa_still_serves(monkeypatch):
    # ESA answers DATA_STRUCTURE=INDIVIDUAL with HTTP 500 "deprecated" (seen 2 Dec 2026); DATAMODEL_STANDARD worked.
    import urllib.parse
    seen = []
    monkeypatch.setattr(bk, '_get', lambda url, **kw: (seen.append(bk.guard_url(url)), _R(b'<VOTABLE/>'))[1])
    bk.datalink(5, 'EPOCH_ASTROMETRY')
    q = urllib.parse.parse_qs(urllib.parse.urlparse(seen[0]).query)
    assert q['DATA_STRUCTURE'] == ['DATAMODEL_STANDARD'] and q['RETRIEVAL_TYPE'] == ['EPOCH_ASTROMETRY']


# ---- a seal counts only once it is on main (audit gap 6, 6 Dec 2026) -------------------------------------------------
def _repo(tmp_path):
    import subprocess
    root = tmp_path / 'repo'
    (root / 'docs' / 'blind_tests').mkdir(parents=True)
    run = lambda *a: subprocess.run(['git', '-C', str(root), *a], check=True, capture_output=True)
    run('init', '-q', '-b', 'main')
    run('config', 'user.email', 'x@example.org'); run('config', 'user.name', 'x')
    return root, run


def test_seal_only_in_a_local_file_is_refused_and_counts_once_committed(tmp_path, monkeypatch):
    root, run = _repo(tmp_path)
    monkeypatch.setattr(bk, 'ROOT', str(root))
    reg = str(root / 'docs' / 'blind_tests' / 'SEALS.csv')
    pred = tmp_path / 'STAGE1.md'; pred.write_text('prediction')
    bk.seal(str(pred), 'T1', seals=reg)
    ok, lines = bk.seal_on_main('T1', seals=reg, ref='main', fetch=False)      # sealed locally, nothing committed
    assert not ok and 'NOT on main' in lines[0]
    run('add', '-A'); run('commit', '-q', '-m', 'seal')
    ok, lines = bk.seal_on_main('T1', seals=reg, ref='main', fetch=False)
    assert ok and 'on main since' in lines[0]
    pred2 = tmp_path / 'predictions.json'; pred2.write_text('{}')
    bk.seal(str(pred2), 'T1', seals=reg)                                       # a second file, not yet committed
    ok, lines = bk.seal_on_main('T1', seals=reg, ref='main', fetch=False)
    assert not ok and sum('NOT on main' in x for x in lines) == 1


def test_no_seal_at_all_is_refused(tmp_path, monkeypatch):
    root, run = _repo(tmp_path)
    monkeypatch.setattr(bk, 'ROOT', str(root))
    ok, lines = bk.seal_on_main('nothing', seals=str(root / 'docs' / 'blind_tests' / 'SEALS.csv'), ref='main', fetch=False)
    assert not ok and 'no seal' in lines[0]


def test_fetch_dr4_refuses_before_the_seal_is_on_main(monkeypatch, tmp_path):
    monkeypatch.setattr(bk, 'seal_on_main', lambda test, **k: (False, [f'{test}: NOT on main']))
    monkeypatch.setattr(bk, 'read_dr4', lambda *a, **k: pytest.fail('DR4 was read before the seal was on main'))
    with pytest.raises(SystemExit) as e:
        bk._main(['fetch-dr4', '123', '--test', 'T1', '--out', str(tmp_path)])
    assert e.value.code == 2
