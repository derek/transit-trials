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
