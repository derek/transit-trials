"""Hunt pre-filter (tools/prefilter.py). Offline: every archive is faked. Each list makes a star "listed" once on
purpose, an unreadable list is UNMEASURED (never "not listed"), and a second copy is used when the first is down."""
import pandas as pd
import pytest

import prefilter as pf


@pytest.fixture(autouse=True)
def fresh_run():
    pf._FAILS.clear(); pf._CONES.clear()


class R:
    def __init__(self, text, status=200):
        self.text, self.status_code = text, status


HTML = '<!doctype html><html><title>Page unavailable</title></html>'

VIZ_HEAD = '#\n# VizieR Astronomical Server\n'
VIZ_T10K = ('#RESOURCE=yCat_42790050\n#Name: J/ApJS/279/50\n#Title: TESS Ten Thousand Catalog: Eclipsing Binaries (Kostov+, 2025)\n'
            '#Table\tJ_ApJS_279_50_table3:\n#Name: J/ApJS/279/50/table3\n#Title: Parameters of the 7936 new eclipsing binary stars (EBs)\n'
            '#Column\tTIC\t(I10)\n#Table\tJ_ApJS_279_50_table2:\n#Name: J/ApJS/279/50/table2\n'
            '#Title: Identifying information for ~900,000 unvetted and unvalidated targets\n'
            'TIC\tRAJ2000\n \tdeg\n----\t----\n 111\t10.0\n\n')
VIZ_T10K_ROW3 = VIZ_T10K.replace('#Column\tTIC\t(I10)\n', '#Column\tTIC\t(I10)\nTIC\tPer\n \td\n----\t----\n 111\t2.5\n\n', 1)
VIZ_TIC = ('#RESOURCE=yCat_4039\n#Name: IV/39\n#Title: TESS Input Catalog version 8.2 (TIC v8.2) (Paegert+, 2021)\n'
           '#Name: IV/39/tic82\n#Title: Transiting Exoplanet Survey Satellite (TESS) Input Catalog - v8.2 (TIC-8.2)\n'
           'TIC\tTmag\n \tmag\n----\t----\n 111\t12.1\n\n')
VIZ_VSX = ('#RESOURCE=yCat_1\n#Name: B/vsx\n#Title: AAVSO International Variable Star Index VSX (Watson+, 2006-)\n'
           '#Name: B/vsx/vsx\n#Title: Variable Star indeX\nName\tType\tPeriod\n \t \td\n----\t----\t----\n'
           'ASASSN-V J1\t%s\t1.234\n\n')


def viz_get(text, down=()):
    def get(url, params=None, timeout=None):
        name = 'VizieR Harvard' if 'harvard' in url else 'VizieR Strasbourg'
        if name in down:
            return R(HTML, 404)
        if params.get('-source') == 'IV/39/tic82':
            return R('TIC\tRAJ2000\tDEJ2000\n \tdeg\tdeg\n--\t--\t--\n  %s\t10.0\t-20.0\n' % params['TIC'])
        return R(VIZ_HEAD + text)
    return get


def tap_post(answers, down=()):
    """answers: list of (substring of the query, csv text). Copies named in `down` answer with an HTML page."""
    def post(url, data=None, timeout=None):
        name = ('Heidelberg' if 'heidelberg' in url else 'ESA' if 'esac' in url
                else 'SIMBAD Strasbourg' if 'unistra' in url else 'SIMBAD Harvard')
        if name in down:
            return R(HTML, 404)
        for key, csv in answers:
            if key in data['QUERY']:
                return R(csv)
        return R('x\n')
    return post


CONE = ('gaiadr4.gaia_source', 'source_id,phot_g_mean_mag,sep\n2045757832953814912,12.0,0.3\n43,17.0,4.0\n')
SID = 2045757832953814912          # a real 19-digit id: a float round-trip would change it
EB_NONE = ('vari_eclipsing_binary', 'source_id,frequency\n')
SIMBAD_NONE = ('FROM basic', 'main_id,otype\n')
EMPTY_GAIA = dict(transit=pd.DataFrame({'source_id': [1], 'period': [1.0]}),
                  compact=pd.DataFrame({'source_id': [1], 'period': [1.0]}),
                  wobble=pd.DataFrame({'source_id': [1], 'm2': [0.01], 'p_planet': [0.9], 'p_lowmass': [0.9]}),
                  ebs={})


def nasa(names=(), tce=()):
    return lambda tic: dict(names=list(names), known_periods=[], host=bool(names), tce_periods=list(tce), fetched={})


def check(gaia=EMPTY_GAIA, viz='', post_answers=(CONE, EB_NONE, SIMBAD_NONE), known=None, down=(), wide=False):
    return pf.check_star(111, 10.0, -20.0, gaia, known or nasa(), viz_get(viz, down), tap_post(post_answers, down),
                         wide=wide)


def test_clean_star_is_unlisted_and_says_which_copies_answered():
    r = check()
    assert r['listed'] == [] and r['unmeasured'] == [] and pf.status_of(r) == 'unlisted'
    assert r['sources']['gaia_cone'] == 'Heidelberg' and r['sources']['vizier'] == 'VizieR Harvard'
    assert r['gaia_source_id'] == str(SID)


def test_nasa_or_t16_name_makes_it_listed():
    r = check(known=nasa(['T16 Roth+2026 P=2.1251']))
    assert pf.status_of(r) == 'listed' and 'T16' in r['listed'][0]


def test_tce_alone_is_only_a_note():
    r = check(known=nasa(tce=[3.5]))
    assert pf.status_of(r) == 'unlisted' and 'TCE' in r['notes'][0]


@pytest.mark.parametrize('key,label', [('transit', 'transit candidate'), ('compact', 'compact-companion')])
def test_each_gaia_list_makes_it_listed(key, label):
    g = dict(EMPTY_GAIA); g[key] = pd.DataFrame({'source_id': [SID], 'period': [3.2]})
    r = check(gaia=g)
    assert pf.status_of(r) == 'listed' and label in r['listed'][0]


def test_gaia_wobble_and_eclipsing_lists_make_it_listed():
    g = dict(EMPTY_GAIA)
    g['wobble'] = pd.DataFrame({'source_id': [SID], 'm2': [0.005], 'p_planet': [1.0], 'p_lowmass': [1.0]})
    assert 'wobble' in check(gaia=g)['listed'][0]
    g = dict(EMPTY_GAIA); g['ebs'] = {SID: 1.5}
    assert 'eclipsing binary' in check(gaia=g)['listed'][0]


def test_a_listed_neighbour_is_a_note_not_a_listing():
    g = dict(EMPTY_GAIA); g['ebs'] = {43: 1.5}
    r = check(gaia=g)
    assert pf.status_of(r) == 'unlisted' and 'neighbour 43' in r['notes'][0]


def test_known_eclipsing_catalogue_with_a_row_makes_it_listed_but_target_lists_do_not():
    assert pf.status_of(check(viz=VIZ_T10K)) == 'unlisted'          # only the 900,000-target table has a row
    r = check(viz=VIZ_T10K_ROW3)
    assert pf.status_of(r) == 'listed' and 'TESS Ten Thousand' in r['listed'][0]


def test_wide_search_counts_planet_or_eclipse_titles_only():
    assert pf.status_of(check(viz=VIZ_T10K, wide=True)) == 'unlisted'
    assert pf.status_of(check(viz=VIZ_TIC, wide=True)) == 'unlisted'      # "Transiting Exoplanet" is a mission name
    other = VIZ_TIC.replace('IV/39/tic82', 'J/AJ/1/2/cands').replace('TESS Input Catalog version 8.2', 'A search').replace(
        'Transiting Exoplanet Survey Satellite (TESS) Input Catalog - v8.2 (TIC-8.2)', 'New transiting planet candidates')
    r = check(viz=other, wide=True)
    assert pf.status_of(r) == 'listed' and 'J/AJ/1/2/cands' in r['listed'][0]
    assert pf.status_of(check(viz=other)) == 'unlisted'                   # not read without --wide


def test_vsx_counts_only_eclipsing_or_transit_types():
    assert pf.status_of(check(viz=VIZ_VSX % 'EA')) == 'listed'
    assert pf.status_of(check(viz=VIZ_VSX % 'EP')) == 'listed'
    r = check(viz=VIZ_VSX % 'ROT')
    assert pf.status_of(r) == 'unlisted' and 'VSX' in r['notes'][0]


def test_simbad_planet_or_eclipsing_type_makes_it_listed():
    r = check(post_answers=(CONE, EB_NONE, ('FROM basic', 'main_id,otype\n"TOI-1 b",Pl\n')))
    assert pf.status_of(r) == 'listed' and 'SIMBAD' in r['listed'][0]


def test_second_copy_is_used_when_the_first_is_down():
    r = check(down=('Heidelberg', 'VizieR Harvard', 'SIMBAD Strasbourg'))
    assert r['unmeasured'] == []
    assert r['sources'] == {'gaia_cone': 'ESA', 'vizier': 'VizieR Strasbourg', 'simbad': 'SIMBAD Harvard',
                            'gaia_dr3_orbits': 'VizieR Strasbourg', 'nasa': r['sources']['nasa']}


def test_every_copy_down_is_unmeasured_never_unlisted():
    r = check(down=('SIMBAD Strasbourg', 'SIMBAD Harvard'))
    assert pf.status_of(r) == 'unlisted, partly unmeasured' and 'SIMBAD' in r['unmeasured'][0]
    r = check(known=lambda tic: dict(names=None, tce_periods=None, fetched={}))
    assert pf.status_of(r) == 'unlisted, partly unmeasured'
    r = pf.check_star(111, 10.0, -20.0, EMPTY_GAIA, None, viz_get(''), tap_post((CONE, EB_NONE, SIMBAD_NONE)))
    assert 'DIPLO' in r['unmeasured'][0]
    g = dict(EMPTY_GAIA); g['transit'] = None
    assert pf.status_of(check(gaia=g)) == 'unlisted, partly unmeasured'


def test_no_position_is_unmeasured():
    r = pf.check_star(111, float('nan'), float('nan'), EMPTY_GAIA, nasa(), viz_get(''), tap_post(()))
    assert pf.status_of(r) == 'unlisted, partly unmeasured'


def test_listed_vizier_answer_that_is_html_is_an_error():
    with pytest.raises(ValueError):
        pf.parse_vizier_all(HTML)


def test_run_puts_unlisted_first_and_writes_three_files(tmp_path, monkeypatch):
    monkeypatch.setattr(pf, 'prepare_gaia', lambda post, cache: (dict(EMPTY_GAIA), {'gaia': 'fake'}))
    stars = pd.DataFrame({'tic': [111, 222], 'ra': [10.0, 10.0], 'dec': [-20.0, -20.0]})
    known = lambda tic: dict(names=['TOI 5.01'] if tic == 111 else [], tce_periods=[], fetched={})
    res, src = pf.run(stars, known, viz_get(''), tap_post((CONE, EB_NONE, SIMBAD_NONE)), workers=1, cache=False)
    res = pf.write(res, src, str(tmp_path))
    assert list(res['tic']) == [222, 111]
    assert list(pd.read_csv(tmp_path / 'to_hunt.csv')['tic']) == [222]
    assert list(pd.read_csv(tmp_path / 'already_listed.csv')['tic']) == [111]
    assert (tmp_path / 'prefilter_sources.json').exists()


def test_a_dead_copy_is_skipped_after_two_failures():
    calls = []
    def post(url, data=None, timeout=None):
        calls.append(url)
        return R(HTML, 404) if 'unistra' in url else R('main_id,otype\n')
    for _ in range(4):
        pf.simbad_types(10.0, -20.0, post=post)
    assert sum('unistra' in u for u in calls) == 2


# ---------------------------------------------------------------- Gaia binary-star orbits (finding F-0019, 7 Dec 2026)

VIZ_DR3_EB = ('#RESOURCE=yCat_1357\n#Name: I/357\n#Title: Gaia DR3 Part 3. Non-single stars (Gaia Collaboration, 2022)\n'
              '#Name: I/357/tboeb\n#Title: Eclipsing binary orbits\nSource\tNSSmodel\tPer\n \t \td\n----\t----\t----\n'
              '2045757832953814912\tEclipsingBinary\t4.20518\n\n')


def with_orbits(orbits):
    g = dict(EMPTY_GAIA); g['orbits'] = orbits
    return g


def test_a_gaia_dr4_orbit_is_a_flag_by_default_and_listed_only_with_skip_binaries():
    g = with_orbits({SID: [('SB2', 2.612936)]})
    r = pf.check_star(111, 10.0, -20.0, g, nasa(), viz_get(''), tap_post((CONE, EB_NONE, SIMBAD_NONE)), period=1.3065)
    assert pf.status_of(r) == 'unlisted' and r['listed'] == []          # a planet hunt still searches it
    assert r['binary'] == ['Gaia DR4 SB2 orbit P=2.6129 d (same period as the signal)']
    r = pf.check_star(111, 10.0, -20.0, g, nasa(), viz_get(''), tap_post((CONE, EB_NONE, SIMBAD_NONE)),
                      period=7.0, skip_binaries=True)
    assert pf.status_of(r) == 'listed' and r['listed'] == ['Gaia DR4 SB2 orbit P=2.6129 d']


def test_a_gaia_dr3_orbit_row_on_vizier_is_found():
    r = pf.check_star(111, 10.0, -20.0, with_orbits({}), nasa(), viz_get(VIZ_DR3_EB),
                      tap_post((CONE, EB_NONE, SIMBAD_NONE)), skip_binaries=True)
    assert 'Gaia DR3 EclipsingBinary orbit P=4.2052 d' in r['listed'] and r['sources']['gaia_dr3_orbits'] == 'VizieR Harvard'


def test_dr3_orbits_use_esa_tap_when_both_vizier_copies_are_down():
    esa = ('gaiadr3.nss_two_body_orbit', 'nss_solution_type,period\nSB1,4.20518\n')
    r = pf.check_star(111, 10.0, -20.0, with_orbits({}), nasa(), viz_get('', down=('VizieR Harvard', 'VizieR Strasbourg')),
                      tap_post((CONE, EB_NONE, SIMBAD_NONE, esa)))
    assert r['binary'] == ['Gaia DR3 SB1 orbit P=4.2052 d'] and r['sources']['gaia_dr3_orbits'] == 'ESA TAP (gaiadr3)'


def test_orbit_lists_that_cannot_be_read_are_unmeasured_when_skipping_and_a_note_otherwise():
    down = viz_get('', down=('VizieR Harvard', 'VizieR Strasbourg'))
    post = tap_post((CONE, EB_NONE, SIMBAD_NONE))        # ESA answers no orbit columns: an error, not "no orbit"
    r = pf.check_star(111, 10.0, -20.0, with_orbits(None), nasa(), down, post, skip_binaries=True)
    assert pf.status_of(r) == 'unlisted, partly unmeasured'
    assert any('Gaia DR4 orbits' in u for u in r['unmeasured']) and any('Gaia DR3 orbits' in u for u in r['unmeasured'])
    pf._FAILS.clear()
    r = pf.check_star(111, 10.0, -20.0, with_orbits(None), nasa(), down, post)
    assert pf.status_of(r) == 'unlisted, partly unmeasured'          # the VizieR lists themselves are down too
    assert any('known-binary check not measured' in n for n in r['notes'])
    assert not any('orbits' in u for u in r['unmeasured'])


def test_dr4_orbits_fall_back_to_answers_saved_in_the_shared_cache(tmp_path, monkeypatch):
    monkeypatch.setenv('SHARED_DATA', str(tmp_path))
    ok = tap_post((('nss_two_body_orbit', 'source_id,solution_type,period\n%d,"SB2",2.612936\n' % SID),))
    found, copy = pf.gaia_dr4_orbits([SID, 43], ok)
    assert found == {SID: [('SB2', 2.612936)], 43: []} and copy == 'Heidelberg'
    pf._FAILS.clear()
    dead = tap_post((), down=('Heidelberg', 'ESA'))
    found, copy = pf.gaia_dr4_orbits([SID, 43], dead)
    assert found == {SID: [('SB2', 2.612936)], 43: []} and copy.startswith('shared cache')
    pf._FAILS.clear()
    with pytest.raises(pf.Unmeasured):                   # an id nobody answered before stays unmeasured
        pf.gaia_dr4_orbits([SID, 44], dead)


def test_same_period_counts_one_two_or_half_the_orbit():
    assert pf.same_period(2.612936, 1.3065) and pf.same_period(2.612936, 2.6130) and pf.same_period(2.0, 4.01)
    assert not pf.same_period(2.612936, 4.928) and not pf.same_period(float('nan'), 1.0) and not pf.same_period(2.0, None)
