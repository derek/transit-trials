"""tools/literature.py: the scripted literature look-up (novelty.literature, information only).

Offline: every source is a fake. The TIC 300560295 fake (TIC 300560295) is built from the answers the real archives
gave on 28 Nov 2026 (cases/TTC-0006/literature/literature_lookup.json): ADS full text on the bare TIC number
finds Chakraborty+2020 and Melton+2024, and the TESS eclipsing-binary catalogue (Prsa+2022) has a row at the
star. Fail on purpose: the case is not new, so the look-up must say 'found' and name those three."""
import literature as lit

TIC = 300560295
NAMES = ['TIC 300560295', 'TYC 9179-1083-1', 'Gaia DR3 5268829762908402560', 'Gaia DR2 5268829762908402560',
         '2MASS J07313981-6807596', 'DTARPS-S 334']


def _ads(term):
    if term == str(TIC):
        return [dict(bibcode='2020MNRAS.499.4011C', title='Hundreds of new periodic signals ... weirddetector', year='2020'),
                dict(bibcode='2024AJ....167..203M', title='DTARPS. II.', year='2024')]
    return []


def _viz(ra, dec, source=None, **kw):
    if source == 'J/ApJS/258/16':
        return {'J/ApJS/258/16/tess-ebs': dict(title='TESS eclipsing binaries (Prsa+, 2022)', n=1, nearest_arcsec=0.4)}
    return {}


CAROUSEL = dict(simbad_names=lambda t: NAMES, simbad_refs=lambda t: ["2021AJ....162..192Z"], ads_search=_ads,
                ads_bibcodes=lambda b: {}, ads_for_vizier=lambda t: dict(bibcode="2022ApJS..258...16P", title="TESS EBs") if t.startswith("J/ApJS/258/16") else None,
                vizier_cone=_viz, vsx_at=lambda t: [], star_position=lambda t: (112.91588, -68.13322))


def _down(*a, **k):
    raise lit.Unavailable('archive down')


def test_carousel_is_found_not_new():
    res = lit.lookup(TIC, sources=CAROUSEL)
    assert res['status'] == 'found'
    ids = {it['id'] for it in res['items']}
    assert {'2020MNRAS.499.4011C', '2024AJ....167..203M', '2021AJ....162..192Z'} <= ids
    assert any(r['table'].startswith('J/ApJS/258/16') for r in res['catalogue_rows'])
    page = [dict(id='2020MNRAS.499.4011C'), dict(id='2022ApJS..258...16P'), dict(id='2024AJ....167..203M'),
            dict(id='CTOI 300560295.01'), dict(id='2021MNRAS.506..150B; doi:10.1093/mnras/stab1242')]
    cmp = lit.compare(res, page)
    assert '2022ApJS..258...16P' in cmp['both']                           # found through the paper of its VizieR table
    assert cmp['page_only'] == ['2021MNRAS.506..150B']                    # page cites it; look-up did not find it
    assert cmp['not_checkable'] == ['CTOI 300560295.01']
    assert [x['id'] for x in cmp['lookup_only']] == ['2021AJ....162..192Z']


def test_page_paper_matched_through_its_table_when_ads_is_down():
    res = lit.lookup(TIC, sources=dict(CAROUSEL, ads_for_vizier=_down))
    cmp = lit.compare(res, [dict(id='2022ApJS..258...16P')])
    assert cmp['both'] == ['2022ApJS..258...16P (catalogue table)']
    assert any(s['source'].startswith('ADS paper') and s['status'] == 'unmeasured' for s in res['searched'])


def test_ads_terms_use_bare_number_and_aliases_not_old_gaia():
    t = lit.ads_terms(TIC, NAMES)
    assert t[0] == '300560295' and 'TYC 9179-1083-1' in t and '5268829762908402560' in t
    assert 'Gaia DR2 5268829762908402560' not in t and 'TIC 300560295' not in t


def test_ads_terms_drop_simbad_type_prefixes():
    # HD 22220 is SIMBAD's 'V* CU Cam'; searched verbatim it matched no paper and a published triple was missed
    t = lit.ads_terms(418292424, ['V* CU Cam', '** CHR 62', 'NAME Some Star', 'HD 22220', 'Cl* NGC 1 X 2'])
    assert 'CU Cam' in t and 'CHR 62' in t and 'Some Star' in t and 'HD 22220' in t and 'NGC 1 X 2' in t
    assert not any(x.startswith(('V*', '*', 'NAME', 'Cl*')) for x in t)


def test_outage_is_unmeasured_never_nothing_found():
    down = dict(simbad_names=_down, simbad_refs=_down, ads_search=_down, vizier_cone=_down, vsx_at=_down,
                star_position=lambda t: (1.0, 2.0))
    res = lit.lookup(1, sources=down)
    assert res['status'] == 'unmeasured'
    assert all(s['status'] == 'unmeasured' for s in res['searched'])


def test_one_core_outage_with_no_hits_is_unmeasured():
    s = dict(CAROUSEL, ads_search=lambda term: [], vizier_cone=lambda *a, **k: {}, simbad_refs=lambda t: [],
             vsx_at=_down)
    assert lit.lookup(1, sources=s)['status'] == 'unmeasured'


def test_only_the_all_catalogue_cone_failing_still_counts_as_answered():
    def viz(ra, dec, source=None, **kw):
        if source is None:
            raise lit.Unavailable('VizieR: timeout')
        return {}
    s = dict(CAROUSEL, ads_search=lambda term: [], vizier_cone=viz, simbad_refs=lambda t: [])
    res = lit.lookup(1, sources=s)
    assert res['status'] == 'nothing found'        # still not proof of novelty: the note says so
    assert 'not proof' in res['note']


def test_no_ads_key_is_unmeasured(monkeypatch):
    monkeypatch.delenv('ADS_API_TOKEN', raising=False)
    try:
        lit.ads_search('300560295')
    except lit.Unavailable as e:
        assert 'ADS_API_TOKEN' in str(e)
    else:
        raise AssertionError('a missing key must be an outage, not an empty answer')


def test_vizier_parser_counts_rows_and_reads_title(monkeypatch):
    text = ('#\n#Title: TESS eclipsing binaries (Prsa+, 2022)\n#Name: J/ApJS/258/16/tess-ebs\n'
            '_r\tTIC\tPer\narcsec\t\td\n------\t---\t---\n0.4\t0300560295\t20.58\n\n')
    class R:
        status_code = 200
        def __init__(self, t): self.text = t
    monkeypatch.setattr(lit.requests, 'request', lambda *a, **k: R(text))
    got = lit.vizier_cone(112.9, -68.1, source='J/ApJS/258/16')
    assert got == {'J/ApJS/258/16/tess-ebs': dict(title='TESS eclipsing binaries (Prsa+, 2022)', n=1, nearest_arcsec=0.4)}
    monkeypatch.setattr(lit.requests, 'request', lambda *a, **k: R('<html>Page unavailable</html>'))
    try:
        lit.vizier_cone(112.9, -68.1, source='J/ApJS/258/16')
    except lit.Unavailable:
        pass
    else:
        raise AssertionError('an error page must be an outage, not zero rows')


def test_ads_url_escapes_ampersand():
    assert lit.ads_url('2021A&A...652A.120I') == 'https://ui.adsabs.harvard.edu/abs/2021A%26A...652A.120I/abstract'


def test_too_common_name_is_dropped_not_counted(monkeypatch):
    class R:
        status_code = 200
        def json(self):
            return {'response': {'numFound': 14662, 'docs': [dict(bibcode='1955Natur.175S1108.', title=['SAO'])]}}
    monkeypatch.setenv('ADS_API_TOKEN', 'x')
    monkeypatch.setattr(lit.requests, 'request', lambda *a, **k: R())
    try:
        lit.ads_search('SAO 249206')
    except lit.TooBroad:
        pass
    else:
        raise AssertionError('a name matching thousands of papers must not count as hits')
    def ads(term):
        if term == 'SAO 249206':
            raise lit.TooBroad('too broad')
        return []
    s = dict(CAROUSEL, simbad_names=lambda t: ['SAO 249206'], ads_search=ads, simbad_refs=lambda t: [],
             vizier_cone=lambda *a, **k: {})
    res = lit.lookup(1, sources=s)
    assert res['items'] == [] and res['status'] == 'nothing found'
    assert any('SAO' in x['query'] and x['status'] == 'unmeasured' for x in res['searched'])
