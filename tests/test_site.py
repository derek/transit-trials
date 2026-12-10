"""The website must build from the committed files, and its honesty rules must hold.

Needs only site/requirements.txt (Jinja2, Markdown, PyYAML); skipped if those are missing.
"""
import copy
import datetime
import json
import glob
import os
import re
import shutil
import sys

import markupsafe
import pytest

pytest.importorskip('jinja2')
pytest.importorskip('markdown')
yaml = pytest.importorskip('yaml')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'site'))
import build as site_build  # noqa: E402

TESTS = yaml.safe_load(open(os.path.join(ROOT, 'site', 'content', 'tests.yaml'), encoding='utf-8'))
CASE_FILES = sorted(glob.glob(os.path.join(ROOT, 'cases', '*', 'case.yaml')))


@pytest.fixture(scope='module')
def built():
    return site_build.build()


def read(*parts):
    return open(os.path.join(site_build.OUT, *parts), encoding='utf-8').read()


def test_builds_one_page_per_case(built):
    assert built['cases'] == len(CASE_FILES) >= 9
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        slug = c['number'].lower()
        html = read('cases', slug, 'index.html')
        assert c['name'] in html and 'Every test, in full' in html


def test_test_summary_has_no_stray_comma(built):
    # The "N results are listed: ..." line once ended in ", ." when the last
    # listed outcome was followed by outcomes with no count.
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        html = read('cases', c['number'].lower(), 'index.html')
        assert not re.search(r',\s*\.</p>', html), c['number']


def test_every_case_folder_has_a_case_file():
    for d in glob.glob(os.path.join(ROOT, 'cases', '*/')):
        assert os.path.exists(os.path.join(d, 'case.yaml')), f'{d} has no case.yaml, so it has no page'


def test_every_search_folder_is_listed_in_runs():
    runs = yaml.safe_load(open(os.path.join(ROOT, 'site', 'content', 'runs.yaml'), encoding='utf-8'))
    site_build.check_search_folders(runs)


def test_unlisted_search_folder_is_rejected(tmp_path):
    # go-red: a search folder that no run claims must stop the build
    (tmp_path / 'TTS-0001').mkdir()
    (tmp_path / 'README.md').write_text('not a folder')
    runs = [{'id': 'a', 'source': 'searches/TTS-0001/numbers.md'}]
    site_build.check_search_folders(runs, str(tmp_path))
    (tmp_path / 'TTS-0002').mkdir()
    with pytest.raises(site_build.SchemaError, match='TTS-0002'):
        site_build.check_search_folders(runs, str(tmp_path))
    runs[0]['folders'] = ['searches/TTS-0002/']
    site_build.check_search_folders(runs, str(tmp_path))


def test_search_folder_not_named_after_its_number_is_rejected(tmp_path):
    # go-red: searches/<name>-<date>/ is the old layout; a folder is named after its TTS number (28 Nov 2026)
    (tmp_path / 'eb-search-2026-11-24').mkdir()
    runs = [{'id': 'a', 'source': 'searches/eb-search-2026-11-24/'}]
    with pytest.raises(site_build.SchemaError, match='named after its search number'):
        site_build.check_search_folders(runs, str(tmp_path))


@pytest.mark.parametrize('breaker', [
    lambda r: r.pop('number'),
    lambda r: r.update(number='TT-0001'),
    lambda r: r.update(number='tts-1'),
    lambda r: r.update(number='TTS-0002'),               # used by the other run
    lambda r: r.update(id='other'),                      # id used twice
])
def test_run_numbers_are_checked(breaker):
    # go-red: every run has a unique search number TTS-NNNN and a unique id
    runs = [{'id': 'one', 'number': 'TTS-0001'}, {'id': 'other', 'number': 'TTS-0002'}]
    site_build.check_run_numbers(copy.deepcopy(runs))
    breaker(runs[0])
    with pytest.raises(site_build.SchemaError):
        site_build.check_run_numbers(runs)


def test_case_folder_must_match_its_number(monkeypatch):
    # go-red: cases/TTC-0023/ holding number TTC-0099 is refused
    with pytest.raises(site_build.SchemaError, match='named after its case number'):
        _load_with(monkeypatch, 'TTC-0024', number='TTC-0099')


def _site_cfg():
    return site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml'))


def test_toolkit_numbers_come_from_the_validation_file(built):
    import json
    cfg = _site_cfg()
    nums = json.load(open(os.path.join(ROOT, cfg['toolkit']['numbers'])))
    rec = nums['toi_recovery']
    limits = read('learn', 'limits', 'index.html')
    assert f"{rec['found']} of {rec['total']}" in limits
    process = read('learn', 'pipeline', 'index.html')
    for key in cfg['toolkit']['stages']:
        assert cfg['toolkit']['stages'][key]['title'] in process


def test_toolkit_number_that_disagrees_with_raw_data_is_rejected(tmp_path):
    import json
    import shutil
    cfg = _site_cfg()
    nums = json.load(open(os.path.join(ROOT, cfg['toolkit']['numbers'])))
    nums['toi_recovery']['found'] += 1
    bad = tmp_path / 'numbers.json'
    bad.write_text(json.dumps(nums))
    cfg['toolkit']['numbers'] = os.path.relpath(str(bad), ROOT)
    with pytest.raises(site_build.SchemaError):
        site_build.load_toolkit(cfg)


def test_toolkit_stage_without_wording_is_rejected():
    cfg = _site_cfg()
    cfg['toolkit']['stages'].pop(next(iter(cfg['toolkit']['stages'])))
    with pytest.raises(site_build.SchemaError):
        site_build.load_toolkit(cfg)


def test_file_paths_in_text_become_links(built, tmp_path):
    repo = 'https://example.org/r'
    (tmp_path / 'calibration').mkdir()
    (tmp_path / 'calibration' / 'gates_v1.yaml').write_text('x')
    html = ('<p>Cutoffs in calibration/gates_v1.yaml. Folder calibration/ and missing calibration/nope.yaml.</p>'
            '<a href="x">calibration/gates_v1.yaml</a><script>var a = "calibration/gates_v1.yaml";</script>')
    out = site_build.linkpaths(html, repo, str(tmp_path))
    assert f'<a class="path" href="{repo}/blob/main/calibration/gates_v1.yaml">calibration/gates_v1.yaml</a>.' in out
    assert f'href="{repo}/tree/main/calibration"' in out
    assert 'missing calibration/nope.yaml.' in out          # no dead links
    assert out.count('<a ') == 3                             # nothing nested inside the existing link or the script
    # the page Derek pointed at: the test table names its files as links
    page = read('learn', 'vetting-tests', 'index.html')
    assert re.search(r'<a class="path" href="[^"]+/blob/main/calibration/vetting_gates_v1\.yaml">', page)


def test_every_search_is_on_the_searches_page(built):
    page = read('searches', 'index.html')
    runs = site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'runs.yaml'))
    for r in runs:
        assert f'href="../searches/{r["number"].lower()}/"' in page
        detail = read('searches', r['number'].lower(), 'index.html')                 # each search has its own page
        assert r['name'] in detail.replace('&#39;', "'") and 'What it could have missed' in detail
    assert 'href="../searches/"' in read('cases', 'index.html')      # in the main navigation


def test_searches_are_listed_newest_first(tmp_path):
    import json
    for name, utc in [('early-2026-01-02', '2026-01-02T03:00:00Z'), ('late-2026-01-02', '2026-01-02T21:30:00Z')]:
        (tmp_path / 'searches' / name).mkdir(parents=True)
        (tmp_path / 'searches' / name / 'provenance.json').write_text(json.dumps({'utc': utc}))
    runs = [{'id': 'late', 'date': '2026-01-02', 'source': 'searches/late-2026-01-02/REPORT.md'},
            {'id': 'untimed', 'date': '2026-01-02', 'source': 'cases/TIC1/REPORT.md'},
            {'id': 'early', 'date': '2026-01-02', 'source': 'searches/early-2026-01-02/'},
            {'id': 'older', 'date': '2026-01-01', 'source': 'cases/TIC2/REPORT.md'},
            {'id': 'stated', 'date': '2026-01-03', 'source': 'cases/TIC3/REPORT.md', 'finished_utc': '2026-01-03T01:00:00Z'}]
    out = site_build.newest_first(runs, str(tmp_path))
    assert [r['id'] for r in out] == ['stated', 'late', 'early', 'untimed', 'older']
    assert out[1]['when_time'] == '21:30 UTC' and out[3]['when_time'] is None      # never a made-up time
    with pytest.raises(site_build.SchemaError):
        site_build.newest_first([{'id': 'bad', 'date': '2026-01-02', 'source': 'x', 'finished_utc': 'teatime'}], str(tmp_path))


def test_cases_page_is_ranked_by_interest_in_two_groups(built):
    # Derek, 2026-11-28: the Cases page is ordered by how interesting each case is, with the filters kept.
    # The separate Highlights block is gone (it repeated the top of the list); old #highlights links still land.
    # Derek, 2026-11-29: possible planets and star systems side by side, each in that same order.
    import yaml
    full = read('cases', 'index.html')
    n = len(glob.glob(os.path.join(ROOT, 'cases', '*', 'case.yaml')))
    assert full.count('class="card caserow casecard"') == n and 'id="highlights"' in full
    assert 'id="planets"' in full and 'id="star-systems"' in full
    places = []
    for part in full.split('class="casegroup ')[1:]:
        p = [int(x) for x in re.findall(r'data-place="(\d+)"', part)]
        assert p == sorted(p)                                        # each group opens on "Most interesting"
        verdicts = re.findall(r'data-verdict="(\w+)" data-origin', part)
        if 'convicted' in verdicts:
            assert all(v == 'convicted' for v in verdicts[verdicts.index('convicted'):])   # ruled-out cases come last
        places += p
    assert sorted(places) == list(range(1, n + 1))                  # every case once, in one of the two groups
    planets = full[full.index('id="planets"'):full.index('id="star-systems"')]
    assert 'data-kind="triple-star"' not in planets and 'data-kind="planet-candidate"' in planets
    assert 'data-filter="kind" hidden' in full                       # old ?kind= links keep working
    assert 'data-sort' in full and '>Newest<' in full and 'Recently updated' in full
    assert 'Search number' in full and full.count('data-search="TTS-') == n      # Derek, 2026-11-28
    assert 'data-filter="publication"' not in full                  # Derek, 2026-11-28: no "Sent out" filter
    assert 'id="order"' in full and 'Every case\'s points' in full    # the order is explained, case by case
    assert 'highlights/' not in read('index.html')         # no page of its own any more
    assert 'url=../cases/#highlights' in read('highlights', 'index.html')   # the old address forwards


def _ranked():
    site = site_build.load_yaml(os.path.join(site_build.HERE, 'content', 'site.yaml'))
    cases = site_build.load_cases(site, TESTS)
    cfg = site_build.load_yaml(os.path.join(site_build.HERE, 'content', 'interest.yaml'))
    return cases, cfg


def test_interest_order_follows_the_rules():
    import interest
    cases, cfg = _ranked()
    order = interest.rank(cases, cfg)
    by = {c['number']: c for c in order}
    assert order[0]['number'] == 'TTC-0007'                         # Ember: our own temperate planet candidate
    # every point has a plain reason, and the reasons add up to the total
    for c in order:
        assert all(why for _, why in c['interest']['parts'])
        assert abs(sum(p for p, _ in c['interest']['parts']) - c['interest']['points']) < 0.05
    # go-red: a vetted case that is ruled out drops below every case still standing
    c = by['TTC-0012']
    c['verdict'], c['verdict_info'] = 'convicted', {'label': 'Ruled out'}
    again = interest.rank(cases, cfg)
    standing = [x for x in again if x['verdict'] != 'convicted']
    assert again.index(c) >= len(standing)


def test_interest_nudge_needs_a_reason():
    import interest
    cases, cfg = _ranked()
    cfg = copy.deepcopy(cfg)
    cfg['nudges'] = {'TTC-0013': {'points': 50, 'why': 'test'}}
    assert interest.rank(cases, cfg)[0]['number'] == 'TTC-0013'      # a nudge moves the case
    for bad in ({'TTC-0013': {'points': 5}}, {'TTC-0013': {'points': 5, 'why': ' '}}, {'TTC-9999': {'points': 1, 'why': 'x'}}):
        cfg['nudges'] = bad
        with pytest.raises(interest.InterestError):
            interest.rank(cases, cfg)


@pytest.mark.parametrize('change', [
    lambda c: c.update(follow_up=[]),                                            # no concrete next step
    lambda c: c.update(follow_up=[{'who': 'someone', 'what': 'y'}]),             # unknown kind of follow-up
    lambda c: c.pop('why_it_matters'),                                           # no reason given
    lambda c: c['highlight'].update(why='x'),                                    # card-only text is not allowed
    lambda c: c['highlight'].update(follow_up=[{'who': 'data', 'what': 'y'}]),   # nor card-only steps
    lambda c: c.update(highlight={}),                                            # no place in the list
])
def test_incomplete_highlight_is_rejected(change):
    import yaml
    path = os.path.join(ROOT, 'cases', 'TTC-0007', 'case.yaml')
    c = yaml.safe_load(open(path, encoding='utf-8'))
    site_build.validate_case(c, path, TESTS)             # fine as it stands
    change(c)
    with pytest.raises(site_build.SchemaError):
        site_build.validate_case(c, path, TESTS)


def test_stylesheet_and_scripts_have_a_version_in_their_address(built):
    # Without this a returning visitor's browser pairs a new page with its saved copy of the old stylesheet.
    for page, name in [(read('index.html'), 'style.css'), (read('index.html'), 'app.js'), (read('index.html'), 'demo.js'),
                       (read('cases', 'index.html'), 'style.css')]:
        assert re.search(r'static/' + re.escape(name) + r'\?v=[0-9a-f]{10}"', page), name


def test_repository_links_point_at_real_files(built):
    repo = site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml'))['repo']
    n = 0
    for page in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True):
        for path in re.findall(re.escape(repo) + r'/(?:blob|tree)/main/([^"#?]+)', open(page, encoding='utf-8').read()):
            n += 1
            assert os.path.exists(os.path.join(ROOT, path)), f'{os.path.relpath(page, site_build.OUT)} links to {path}, which is not in the repository'
    assert n > 20


def test_missing_source_file_is_rejected():
    with pytest.raises(site_build.SchemaError, match='not a file'):
        site_build.repo_href({'repo': 'https://example.org/r'}, 'TTC-0016', 'data/no_such_file.json')



    for path in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True):
        if path.endswith('404.html'):
            continue
        html = open(path, encoding='utf-8').read()
        for href in re.findall(r'(?:href|src)="([^"#]+)(?:#[^"]*)?"', html):
            if re.match(r'https?:|mailto:|data:', href):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(path), href.split("?")[0]))   # ?v= is the cache version
            if os.path.isdir(target):
                target = os.path.join(target, 'index.html')
            assert os.path.exists(target), f'{os.path.relpath(path, site_build.OUT)} links to missing {href}'


def test_never_calls_a_candidate_a_planet(built):
    """AGENTS.md: no "b" names, and nothing presented as a confirmed planet."""
    for path in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True):
        text = re.sub(r'<[^>]+>', ' ', open(path, encoding='utf-8').read())
        text = text.replace('Nothing here is a confirmed planet', '')      # the footer's disclaimer
        assert not re.search(r'TIC ?\d+ ?b\b', text), path
        assert not re.search(r'\b(is|are) (a |an )?(new |confirmed )planets?\b', text), path
    assert 'confirmed planets. Candidates only' in read('index.html')


def test_origin_and_publication_are_shown(built):
    toi = read('cases', 'ttc-0017', 'index.html')
    assert 'Origin: NASA candidate' in toi and 'exofop.ipac.caltech.edu' in toi and 'What the source says' in toi
    own = read('cases', 'ttc-0016', 'index.html')
    assert 'Origin: Our find' in own and 'Publication: Not submitted' in own
    ember = read('cases', 'ttc-0007', 'index.html')
    assert 'Paper drafted' not in ember  # drafts are not shown (Derek, 27 Nov)
    # Derek published Ember's data record on Zenodo himself (28 Nov 2026): shown with its link and a plain note
    assert 'Publication: Data archived' in ember and 'doi.org/10.5281/zenodo.24621292' in ember and 'not peer reviewed' in ember
    gaia = read('cases', 'ttc-0023', 'index.html')
    assert 'Origin: From a candidate list' in gaia and 'Reported by others' not in gaia and 'Who found what' in gaia
    cards = read('cases', 'index.html')
    assert 'data-origin="toi"' in cards and 'data-publication="drafted"' not in cards


def test_images_have_alt_text(built):
    for path in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True):
        for img in re.findall(r'<img\b[^>]*>', open(path, encoding='utf-8').read()):
            assert re.search(r'alt="[^"]+"', img), f'{path}: {img}'


def test_case_movie_on_stowaway_page(built):
    """Derek, 28 Nov 2026: TESS image movies (first on Stowaway); since 29 Nov every case gets one or says why not."""
    page = read('cases', 'ttc-0003', 'index.html')
    mv = json.load(open(os.path.join(ROOT, 'site', 'content', 'case-images', 'TTC-0003', 'movie.json'), encoding='utf-8'))
    assert '<video' in page and 'src="movie.mp4"' in page and 'poster="movie-poster.png"' in page
    assert f'fades by about {round(mv["pixel_fade_percent"])}%' in page and f'One {mv["event"]}, frame by frame' in page
    for f in ('movie.mp4', 'movie-poster.png'):
        assert os.path.exists(os.path.join(site_build.OUT, 'cases', 'ttc-0003', f))
    ember = read('cases', 'ttc-0007', 'index.html')    # Ember: too faint for TESS's pixels, but still gets a stacked movie (30 Nov 2026)
    assert '<video' in ember and 'no dip is detectable here' in ember


def test_planet_movie_on_goliath_page(built):
    """Derek, 30 Nov 2026: planet cases get a stacked-transit movie when the stack passes its limits (Goliath only so far)."""
    page = read('cases', 'ttc-0023', 'index.html')
    mv = json.load(open(os.path.join(ROOT, 'site', 'content', 'case-images', 'TTC-0023', 'movie.json'), encoding='utf-8'))
    assert mv['stacked'] and '<video' in page and f'stacked from {mv["transits_stacked"]} transits' in page
    assert 'make_planet_movie.py' in page
    # the limits the tool enforces (site/tools/make_planet_movie.py) hold for every shipped stacked movie
    for p in glob.glob(os.path.join(ROOT, 'site', 'content', 'case-images', '*', 'movie.json')):
        m = json.load(open(p, encoding='utf-8'))
        if m.get('stacked') and m.get('detected', True):
            assert m['transits_stacked'] >= 5 and m['pixel_fade_sigma'] >= 5 and m['loss_offset_pixels'] <= 1.5, p


def test_planet_movie_tool_refuses_faint_stacks():
    """Go-red: the limits exist and a made-up faint stack would be refused (a stack under 5 sigma is not a movie)."""
    src = open(os.path.join(ROOT, 'site', 'tools', 'make_planet_movie.py'), encoding='utf-8').read()
    assert 'MIN_TRANSITS, MIN_SIGMA' in src and 'stacked dip {100 * depth:.3f}% is only' in src
    assert "raise SystemExit(f'not centred" in src and 'detected = not refused' in src
    # a faint stack is shipped but labelled: every stacked movie that failed a limit must say so
    for p in glob.glob(os.path.join(ROOT, 'site', 'content', 'case-images', '*', 'movie.json')):
        m = json.load(open(p, encoding='utf-8'))
        if m.get('stacked') and m.get('detected') is False:
            assert m['not_detected_because'], p


def test_case_movie_missing_file_fails(tmp_path, monkeypatch):
    d = tmp_path / 'content' / 'case-images' / 'TTC-9999'
    d.mkdir(parents=True)
    (d / 'movie.json').write_text(json.dumps({'file': 'movie.mp4', 'poster': 'movie-poster.png'}))
    monkeypatch.setattr(site_build, 'HERE', str(tmp_path))
    with pytest.raises(site_build.SchemaError, match='movie.mp4 listed in movie.json but missing'):
        site_build.load_case_movie('TTC-9999')


# ---- case media (Derek, 29 Nov 2026): every case gets a TESS movie, every triple an orbit player, or says why not ----
def media_cases():
    return [{'folder': 'TTC-9001', 'id': 'TIC 1', 'kind': 'triple-star', 'movie': {'file': 'movie.mp4'}, 'orbit_sim': {'rows': []}},
            {'folder': 'TTC-9002', 'id': 'TIC 2', 'kind': 'planet-candidate', 'movie': None, 'orbit_sim': None}]


def media_ok():
    return {'no_movie': {'TTC-9002': {'reason': 'too-shallow', 'note': '0.05% dip'}}}


def test_case_media_passes_when_complete():
    site_build.check_case_media(media_cases(), media_ok())


@pytest.mark.parametrize('breaker, why', [
    (lambda cs, m: m['no_movie'].pop('TTC-9002'), 'has no TESS image movie'),
    (lambda cs, m: cs[0].__setitem__('orbit_sim', None), 'multi-star case with no orbit player'),
    (lambda cs, m: m['no_movie'].__setitem__('TTC-9001', {'reason': 'too-shallow', 'note': 'x'}), 'remove it from no_movie'),
    (lambda cs, m: m.__setitem__('no_orbit_player', {'TTC-9001': {'reason': 'pending', 'note': 'x'}}), 'remove it from no_orbit_player'),
    (lambda cs, m: cs[1].__setitem__('kind', 'eclipsing-binary'), 'multi-star case with no orbit player'),
    (lambda cs, m: cs[1].__setitem__('kind', 'quadruple-star'), 'two eclipsing pairs and no orbit player'),
    (lambda cs, m: cs[0].__setitem__('kind', 'quadruple-star'), 'drawn by quad-sim.json'),
    (lambda cs, m: m.__setitem__('no_orbit_player', {'TTC-9002': {'reason': 'no-orbit-data', 'note': 'x'}}), 'not a multi-star case'),
    (lambda cs, m: m['no_movie']['TTC-9002'].__setitem__('reason', 'too hard'), 'needs a reason'),
    (lambda cs, m: m['no_movie']['TTC-9002'].__setitem__('note', ' '), 'needs a note'),
    (lambda cs, m: m['no_movie'].__setitem__('TTC-0000', {'reason': 'too-shallow', 'note': 'x'}), 'not a case folder'),
])
def test_case_media_gaps_fail_the_build(breaker, why):
    cs, m = media_cases(), media_ok()
    breaker(cs, m)
    with pytest.raises(site_build.SchemaError, match=why):
        site_build.check_case_media(cs, m)


def test_every_star_system_has_an_orbit_player(built):
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        if c['kind'] in site_build.MULTI_STAR_KINDS:
            sim = 'quad-sim.json' if c['kind'] == 'quadruple-star' else 'orbit-sim.json'
            assert os.path.exists(os.path.join(os.path.dirname(f), sim)), f


def test_quadruple_case_has_the_two_pair_player(built):
    # Derek, 29 Nov 2026: a known quadruple (two eclipsing pairs) with details and an animation
    page = read('cases', 'ttc-0035', 'index.html')
    assert 'id="quad-sim"' in page and re.search(r'static/quad\.js\?v=\w+', page) and 'orbit.js' not in page
    assert '<video' in page and os.path.exists(os.path.join(site_build.OUT, 'cases', 'ttc-0035', 'quad-sim.json'))
    sim = json.load(open(os.path.join(ROOT, 'cases', 'TTC-0035', 'quad-sim.json'), encoding='utf-8'))
    pub = json.load(open(os.path.join(ROOT, sim['source']), encoding='utf-8'))
    assert sim['masses'] == [pub['stars'][k]['mass'] for k in ('Aa', 'Ab', 'Ba', 'Bb')]
    assert sim['orbits']['AB']['P'] == pub['orbits']['AB']['P_days']
    assert sim['periods'][0] == pytest.approx(pub['orbits']['A']['mean_eclipse_period_days'], abs=0.01)


@pytest.mark.parametrize('breaker, why', [
    (lambda d: d.pop('caveat'), 'missing'),
    (lambda d: d['masses'].pop(), 'four masses'),
    (lambda d: d.__setitem__('light', [0.5, 0.5, 0.5, 0.5]), 'add up to 1'),
    (lambda d: d['orbits'].pop('AB'), 'three orbits'),
    (lambda d: d['orbits']['A'].__setitem__('e', 1.3), 'impossible'),
    (lambda d: d['orbits']['B'].__setitem__('w', float('nan')), 'needs the numbers'),
    (lambda d: d.__setitem__('start_year', 1900), 'inside years'),
    (lambda d: d.__setitem__('source', 'cases/nowhere.json'), 'not in the repository'),
])
def test_broken_quad_data_is_rejected(breaker, why):
    good = json.load(open(os.path.join(ROOT, 'cases', 'TTC-0035', 'quad-sim.json'), encoding='utf-8'))
    site_build.check_quad_sim(copy.deepcopy(good), 'TICx')
    bad = copy.deepcopy(good)
    breaker(bad)
    with pytest.raises(site_build.SchemaError, match=why):
        site_build.check_quad_sim(bad, 'TICx')


def test_new_triples_have_movie_and_orbit_player(built):
    for slug in ('ttc-0032', 'ttc-0033', 'ttc-0034'):
        page = read('cases', slug, 'index.html')
        assert '<video' in page and 'id="orbit-sim"' in page, slug


# ---- go-red: the schema check must be able to fail ----
def good_case():
    path = os.path.join(ROOT, 'cases', 'TTC-0016', 'case.yaml')
    return yaml.safe_load(open(path, encoding='utf-8')), path


def test_good_case_passes():
    c, path = good_case()
    site_build.validate_case(c, path, TESTS)


def breakers():
    def drop(k):
        return lambda c: c.pop(k)

    def fact_without_source(c):
        c['facts'][0].pop('source')

    def unknown_test(c):
        c['tests'][0]['test'] = 'vibes'

    def bad_outcome(c):
        c['tests'][0]['outcome'] = 'probably'

    def convicted_without_failure(c):
        for t in c['tests']:
            t['outcome'] = 'pass'

    def highlight_on_a_lead(c):
        c['verdict'] = 'lead'
        c['highlight'] = {'rank': 1}
        c['why_it_matters'] = 'x'
        c['follow_up'] = [{'who': 'data', 'what': 'y'}]

    def bad_origin(c):
        c['origin'] = 'rumour'

    def outside_origin_without_source(c):
        c['origin'] = 'external'

    def source_without_link(c):
        c['origin'] = 'external'
        c['sources'] = [{'label': 'A preprint', 'fetched': '2026-11-26', 'claim': 'x'}]

    def source_without_claim(c):
        c['origin'] = 'toi'
        c['sources'] = [{'label': 'ExoFOP', 'url': 'https://example.org/x', 'fetched': '2026-11-26'}]

    def literature_without_id(c):
        c['literature'] = {'checked': '2026-11-28', 'searched': 'ADS full text',
                           'items': [{'label': 'A paper', 'url': 'https://example.org/x', 'says': 'x'}]}

    def literature_without_says(c):
        c['literature'] = {'checked': '2026-11-28', 'searched': 'ADS full text',
                           'items': [{'label': 'A paper', 'url': 'https://example.org/x', 'id': '2020AJ....160....1X'}]}

    def literature_lookup_for_another_star(c):
        c['id'] = 'TIC 1'          # the case folder's literature_lookup.json is for its real star

    def literature_without_date(c):
        c['literature'] = {'searched': 'ADS full text', 'items': []}

    def bad_publication(c):
        c['publication'] = {'state': 'famous'}

    def submitted_without_go_ahead(c):
        c['publication'] = {'state': 'submitted', 'where': 'A journal', 'date': '2026-12-01'}

    def archived_without_link(c):
        c['publication'] = {'state': 'archived', 'where': 'Zenodo', 'date': '2026-12-01', 'go_ahead': '2026-11-30'}

    def published_without_link(c):
        c['publication'] = {'state': 'published', 'where': 'A journal', 'date': '2026-12-01', 'go_ahead': '2026-11-30'}

    def b_name(c):
        c['headline'] = 'TIC 278139343 b is a planet'

    def wrong_folder(c):
        c['number'] = 'TTC-0999'          # the folder is named after the case number

    def missing_figure(c):
        c['figures'] = [{'src': 'figures/nope.png', 'alt': 'x', 'caption': 'x'}]

    def no_alt(c):
        c['figures'][0].pop('alt')

    def star_row_without_source(c):
        c['star'] = {'rows': [{'label': 'Spin', 'value': 'none found'}]}

    def star_without_rows(c):
        c['star'] = {'intro': 'x', 'rows': []}

    def bad_code_name(c):
        c['code_name'] = 'ember 2'

    def status_line_claims_a_higher_tier(c):
        c['status_line'] = 'Strong candidate. Not confirmed.'

    def star_row_bad_kind(c):
        c['star'] = {'rows': [{'label': 'Age', 'value': 'old', 'source': 'x.json', 'kind': 'vibes'}]}

    def no_versions(c):
        c.pop('versions')

    def version_not_quoted(c):
        c['versions'][-1]['version'] = 1.0

    def version_unknown_pipeline(c):
        c['versions'][-1]['pipeline'] = 'v9.9'

    def version_wrong_verdict(c):
        c['versions'][-1]['verdict'] = 'lead'

    def verdict_change_without_major_bump(c):
        v = dict(c['versions'][-1], version='1.1', verdict='lead', why='x')
        c['versions'].append(v)
        c['verdict'] = 'lead'
        c['history'].append({'date': v['date'], 'verdict': 'lead', 'why': 'x'})
        c['follow_up'] = [{'who': 'data', 'what': 'y'}]

    def number_change_with_major_bump(c):
        c['versions'].append(dict(c['versions'][-1], version='2.0', why='x'))

    def version_goes_down(c):
        c['versions'].append(dict(c['versions'][-1], version='1.0', why='x'))   # not higher than the one before

    def new_score_without_new_version(c):
        c['scores_updated'] = '2099-01-01'

    def verdict_change_without_new_version(c):
        c['history'].append({'date': '2099-01-01', 'verdict': c['verdict'], 'why': 'x'})

    def bad_doi(c):
        c['versions'][-1]['doi'] = 'zenodo 123'

    def misspelt_field(c):
        c['follow_ups'] = c.pop('next_steps', ['x'])      # a typo is an unknown field, not a missing optional one

    def unknown_nested_field(c):
        c['tests'][0]['outcomes'] = 'pass'

    def number_where_text_belongs(c):
        c['facts'][0]['value'] = 11.7

    def order_not_a_number(c):
        c['order'] = 'ten'

    def date_in_words(c):
        c['found']['date'] = '28 Nov 2026'

    def date_with_a_time(c):
        c['history'][0]['date'] = datetime.datetime(2026, 11, 26, 8, 0)

    def empty_text(c):
        c['headline'] = '   '

    def caveat_not_text(c):
        c['caveats'] = [{'text': 'x'}]

    def related_bad_verdict(c):
        c['related'] = [{'name': 'TIC 1', 'verdict': 'planet', 'text': 'x'}]

    def prediction_bad_status(c):
        c['predictions'] = [{'id': 'P1', 'made': '2026-11-28', 'check_by': '2026-12-02', 'when': 'Gaia DR4', 'claim': 'x',
                             'who': 'data', 'how': 'x', 'basis': 'x', 'blind': 'full', 'status': 'probably'}]

    return [misspelt_field, unknown_nested_field, number_where_text_belongs, order_not_a_number, date_in_words,
            date_with_a_time, empty_text, caveat_not_text, related_bad_verdict, prediction_bad_status,
            no_versions, version_not_quoted, version_unknown_pipeline, version_wrong_verdict,
            verdict_change_without_major_bump, number_change_with_major_bump, version_goes_down,
            new_score_without_new_version, verdict_change_without_new_version, bad_doi,
            status_line_claims_a_higher_tier, bad_code_name, star_row_without_source, star_without_rows, star_row_bad_kind, drop('verdict'), drop('tests'), drop('facts'), drop('status_line'), fact_without_source, unknown_test,
            bad_outcome, convicted_without_failure, b_name, wrong_folder, missing_figure, no_alt,
            highlight_on_a_lead, bad_origin, outside_origin_without_source, source_without_link, source_without_claim,
            literature_without_id, literature_without_says, literature_without_date, drop('literature'),
            literature_lookup_for_another_star,
            bad_publication, submitted_without_go_ahead, archived_without_link, published_without_link,
            lambda c: c.update(verdict='planet'), lambda c: c.update(kind='thing'), lambda c: c.update(schema=2)]


@pytest.mark.parametrize('breaker', breakers())
def test_broken_case_is_rejected(breaker):
    c, path = good_case()
    c = copy.deepcopy(c)
    breaker(c)
    with pytest.raises(site_build.SchemaError):
        site_build.validate_case(c, path, TESTS)


def test_unmeasured_is_not_shown_as_passed(built):
    """A case with an unmeasured test must show it as unmeasured on its page.
    (TIC 38699429: Gaia could not measure its velocity. Until 26 Nov 2026 this used TIC 193980106, whose
    one unmeasured row, SIMBAD unreachable, has since been measured.)"""
    html = read('cases', 'ttc-0007', 'index.html')
    assert 'Unmeasured' in html


def test_matrix_marks_not_applicable_cells(built):
    """Star-pair tests on a planet candidate show "n/a"; tests that apply but were never run stay empty."""
    html = read('learn', 'test-grid', 'index.html')
    assert 'title="Does not apply to this kind of case">n/a<' in html
    for k, t in TESTS.items():
        assert t.get('applies_to'), f'{k} needs applies_to'
        assert set(t['applies_to']) <= set(site_build.KINDS), k


def test_test_without_applies_to_is_rejected(monkeypatch):
    bad = copy.deepcopy(TESTS)
    del bad['known']['applies_to']
    real = site_build.load_yaml
    monkeypatch.setattr(site_build, 'load_yaml', lambda p: bad if p.endswith('tests.yaml') else real(p))
    with pytest.raises(site_build.SchemaError, match='applies_to'):
        site_build.build()


# ---- TRICERATOPS scores on case pages (Giacalone et al. 2021 zones) ----

TRI = _site_cfg()['triceratops']


def _tri_case(tmp_path, outcome, runs, adjusted=None):
    """A minimal case folder with TRICERATOPS run files, for go-red checks."""
    d = tmp_path / 'TIC1'
    (d / 'data').mkdir(parents=True)
    for i, (fpp, nfpp) in enumerate(runs, 1):
        (d / 'data' / f'tri_s{i}.json').write_text(json.dumps({'FPP': fpp, 'NFPP': nfpp}))
    if adjusted:
        (d / 'data' / 'fpp_adjusted.json').write_text(json.dumps(adjusted))
    c = {'id': 'TIC 1', 'tests': [{'test': 'fpp', 'outcome': outcome, 'result': 'x'}]}
    c['tri'] = site_build.load_triceratops(c, str(d), TRI)
    return c


def test_tri_zones_follow_the_paper():
    z = lambda f, n: site_build.tri_zone(f, n, TRI)
    assert z(0.0149, 0.0009) == 'validated'
    assert z(0.015, 0.0009) == 'likely'          # on the line is not below it
    assert z(0.0149, 0.001) == 'undecided'       # NFPP too high for either planet zone
    assert z(0.49, 0.0) == 'likely'
    assert z(0.5, 0.0) == 'fp_favoured'
    assert z(0.6, 0.11) == 'nearby'
    assert z(None, 0.0) == 'unmeasured' and z(0.01, float('nan')) == 'unmeasured'


def test_tri_validation_line_matches_frozen_calibration(tmp_path):
    site_build.check_tri_thresholds(TRI)                      # the real files agree
    (tmp_path / 'deep_tests_v1.yaml').write_text('triceratops: {validate_below: 0.015}\n')
    (tmp_path / 'deep_tests_v2.yaml').write_text('triceratops: {validate_below: 0.01}\n')
    with pytest.raises(site_build.SchemaError, match='differs'):   # go-red: the newest version wins
        site_build.check_tri_thresholds(TRI, str(tmp_path))


def test_fpp_pass_outside_validation_zone_is_rejected(tmp_path):
    ok = _tri_case(tmp_path / 'a', 'pass', [(0.004, 0.0), (0.009, 0.0)])
    site_build.check_tri_consistency(ok)
    for runs in ([(0.004, 0.0), (0.02, 0.0)],      # one run above 1.5%: the worst run counts
                 [(0.004, 0.002)]):                 # FPP fine, NFPP above 0.1%
        bad = _tri_case(tmp_path / str(len(runs)) / str(runs[-1][1]), 'pass', runs)
        with pytest.raises(site_build.SchemaError, match='not in the validation zone'):
            site_build.check_tri_consistency(bad)
    site_build.check_tri_consistency(_tri_case(tmp_path / 'b', 'caveat', [(0.075, 0.0)]))


def test_fpp_result_without_raw_output_is_rejected(tmp_path):
    (tmp_path / 'TIC1').mkdir()
    c = {'id': 'TIC 1', 'tests': [{'test': 'fpp', 'outcome': 'caveat', 'result': 'x'}]}
    c['tri'] = site_build.load_triceratops(c, str(tmp_path / 'TIC1'), TRI)
    assert c['tri'] is None
    with pytest.raises(site_build.SchemaError, match='no TRICERATOPS run output'):
        site_build.check_tri_consistency(c)


def test_unmeasured_triceratops_is_never_a_pass(tmp_path):
    d = tmp_path / 'TIC1'
    d.mkdir()
    (d / 'results.json').write_text(json.dumps({'checks': [
        {'test': 'fpp.triceratops', 'outcome': 'unmeasured', 'value': None, 'extra': {}}]}))
    c = {'id': 'TIC 1', 'tests': [{'test': 'fpp', 'outcome': 'pass', 'result': 'x'}]}
    c['tri'] = site_build.load_triceratops(c, str(d), TRI)
    assert c['tri']['head']['zone'] == 'unmeasured' and c['tri']['unmeasured'] == 1
    with pytest.raises(site_build.SchemaError):
        site_build.check_tri_consistency(c)
    # a missing NFPP is unmeasured too, not zero
    (d / 'results.json').write_text(json.dumps({'checks': [
        {'test': 'fpp.triceratops', 'outcome': 'info', 'value': 0.001, 'extra': {}}]}))
    assert site_build.load_triceratops(c, str(d), TRI)['head']['zone'] == 'unmeasured'


def test_adjusted_scores_need_nearby_scenarios_removed_to_zero_nfpp(tmp_path):
    c = _tri_case(tmp_path / 'a', 'caveat', [(0.17, 0.10), (0.19, 0.13)],
                  {'fpp_adjusted': [0.075, 0.075], 'removed_scenarios': ['NTP', 'NEB', 'NEBx2P']})
    assert [s['zone'] for s in c['tri']['sets']] == ['nearby', 'likely']
    assert c['tri']['head']['nfpp_text'] == '0%'
    c = _tri_case(tmp_path / 'b', 'caveat', [(0.20, 0.0005)],
                  {'fpp_adjusted': [0.06], 'removed_scenarios': ['EB']})
    assert c['tri']['head']['nfpp_text'] == '0.05%'     # NFPP not recomputed: the raw value is kept


def test_many_runs_headline_is_the_mean_and_replaced_runs_stay_out(tmp_path):
    d = tmp_path / 'TIC1'
    (d / 'data').mkdir(parents=True)
    (d / 'data' / 'many.json').write_text(json.dumps({'runs': [[0.010, 0.004], [0.012, 0.005], [0.014, 0.006], [0.016, 0.005], [0.018, 0.005]]}))
    (d / 'data' / 'triceratops_run1.txt').write_text('FPP 0.17 NFPP 0.10\n')
    (d / 'data' / 'fpp_adjusted.json').write_text(json.dumps({'fpp_adjusted': [0.075], 'removed_scenarios': ['NTP', 'NEB', 'NEBx2P']}))
    spec = {'runs': ['data/many.json'], 'adjusted': False, 'superseded': ['data/triceratops_run*.txt'], 'superseded_note': 'old inputs'}
    c = {'id': 'TIC 1', 'tests': [], 'triceratops': spec}
    tri = site_build.load_triceratops(c, str(d), TRI)
    assert tri['n_runs'] == 5 and len(tri['sets']) == 1          # the hand-adjusted file is not layered on top
    assert tri['head']['fpp_text'] == '1.4%' and tri['head']['fpp_range'] == '1.0% to 1.8%'
    assert tri['head']['zone'] == 'undecided'                    # mean FPP under 1.5% but NFPP 0.5%: not validated
    assert [h['fpp'] for h in tri['history']] == [0.17] and '17%' not in str(tri['strip'])
    with pytest.raises(site_build.SchemaError):                  # go-red: replaced runs need a stated reason
        site_build.load_triceratops({'id': 'TIC 1', 'tests': [], 'triceratops': dict(spec, superseded_note='')}, str(d), TRI)
    with pytest.raises(site_build.SchemaError):                  # go-red: a pattern that matches nothing
        site_build.load_triceratops({'id': 'TIC 1', 'tests': [], 'triceratops': dict(spec, superseded=['data/nope*.txt'])}, str(d), TRI)


def test_case_pages_show_triceratops_scores(built):
    html = read('cases', 'ttc-0007', 'index.html')
    panel = html[html.index('id="fpp"'):html.index('</section>', html.index('id="fpp"'))]
    assert 'FPP' in panel and 'NFPP' in panel and 'Giacalone' in panel
    # the headline is the 20-run mean with its range; the runs it replaced are listed as history, not plotted
    stats = panel[panel.index('class="tristats"'):panel.index('The usual lines')]
    assert '1.4%' in stats and 'Mean of 20 runs' in stats and '0.53%' in stats
    assert '17%' not in stats and '7.5%' not in stats
    assert 'Earlier runs, now replaced' in panel and '17% to 19%' in panel and 'Earlier run, replaced' in panel
    assert panel.count('class="dot raw" cx') == 40      # 20 runs x (FPP, NFPP); no dot for a replaced run
    assert 'Not in either planet zone' in panel         # NFPP above 0.1%: not validated, not "likely planet"
    other = read('cases', 'ttc-0021', 'index.html')
    assert 'records this test as “fail”' in other      # the log's "fail" is explained next to the scores
    cards = read('index.html')                           # the homepage Highlights keep the full card (Cases page: short cards)
    assert re.search(r'Planet probability</span> <strong>98.6%</strong>', cards)   # 100% - FPP 1.4%
    for f in CASE_FILES:                                 # every fpp result shows its numbers
        c = yaml.safe_load(open(f, encoding='utf-8'))
        if any(t['test'] == 'fpp' and t['outcome'] != 'unmeasured' for t in c['tests']):
            assert 'id="fpp"' in read('cases', c['number'].lower(), 'index.html'), c['id']


def test_star_section_is_shown_with_sources_and_labels(built):
    html = read('cases', 'ttc-0007', 'index.html')
    assert 'id="star"' in html and 'The star' in html
    assert '>estimate<' in html and '>not found<' in html
    assert 'star/data/flare_summary.json' in html


def test_orbit_player_is_only_on_cases_with_orbit_data(built):
    with_sim = [f for f in CASE_FILES if os.path.exists(os.path.join(os.path.dirname(f), 'orbit-sim.json'))]
    assert with_sim, 'no case has an orbit-sim.json'
    for f in CASE_FILES:
        slug = yaml.safe_load(open(f, encoding='utf-8'))['number'].lower()
        html = read('cases', slug, 'index.html')
        if f in with_sim:
            assert 'id="orbit-sim"' in html and re.search(r'static/orbit\.js\?v=\w+', html)
            assert os.path.exists(os.path.join(site_build.OUT, 'cases', slug, 'orbit-sim.json'))
            sim = json.load(open(os.path.join(os.path.dirname(f), 'orbit-sim.json'), encoding='utf-8'))
            if sim.get('pair_only'):
                key = html[html.index('orbitkey'):]
                assert 'This plays the orbit of the eclipsing pair' in html and 'star-target' not in key[:key.index('</ul>')]
            else:
                assert "forecast or back-cast, not measurements" in html
        else:
            assert 'id="orbit-sim"' not in html and 'orbit.js' not in html


def test_orbit_data_matches_the_fit_it_names():
    for f in glob.glob(os.path.join(ROOT, 'cases', '*', 'orbit-sim.json')):
        d = json.load(open(f, encoding='utf-8'))
        fit = json.load(open(os.path.join(ROOT, d['source']), encoding='utf-8'))
        assert d['masses'] == pytest.approx([fit['m1'], fit['m2'], fit['m3']], abs=1e-3)
        assert d['radii'] == pytest.approx([fit['R1'], fit['R2']], abs=1e-3)
        assert d['light'][2] == pytest.approx(fit['l3'], abs=1e-3)
        row = min(d['rows'], key=lambda r: abs(r[0] - fit['Tp2']))
        assert row[7] == pytest.approx(fit['P1'], rel=2e-3) and row[14] == pytest.approx(fit['P2'], rel=2e-2)


@pytest.mark.parametrize('breaker, why', [
    (lambda d: d.pop('measured_years'), 'missing'),
    (lambda d: d['rows'].pop(), 'one full row'),
    (lambda d: d['rows'][3].__setitem__(2, 1.2), 'impossible'),
    (lambda d: d['rows'][3].__setitem__(5, float('nan')), 'must be a number'),
    (lambda d: d['years'].__setitem__(4, d['years'][4] + 0.1), 'evenly spaced'),
    (lambda d: d.__setitem__('light', [0.5, 0.5, 0.5]), 'add up to 1'),
    (lambda d: d.__setitem__('source', 'cases/nowhere/best_fit.json'), 'not in the repository'),
    (lambda d: d.__setitem__('sizes', [6, 0, 9]), 'drawn disc sizes'),
    (lambda d: d.__setitem__('caveat', ''), 'line of text'),
    (lambda d: d.update(pair_only=True, masses=d['masses'][:2] + [0.5]), 'pair-only file must give'),
])
def test_broken_orbit_data_is_rejected(breaker, why):
    f = sorted(glob.glob(os.path.join(ROOT, 'cases', '*', 'orbit-sim.json')))[0]
    good = json.load(open(f, encoding='utf-8'))
    site_build.check_orbit_sim(copy.deepcopy(good), 'TICx')
    bad = copy.deepcopy(good)
    breaker(bad)
    with pytest.raises(site_build.SchemaError, match=why):
        site_build.check_orbit_sim(bad, 'TICx')


def test_case_groups_hold_every_kind_once():
    # go-red: a kind in no group (its cases would vanish from the Cases page) or in two stops the build
    site = {'kinds': {'a': {}, 'b': {}}, 'case_groups': [{'id': 'x', 'kinds': ['a']}]}
    with pytest.raises(site_build.SchemaError, match='exactly one'):
        site_build.case_groups(site, [])
    site['case_groups'].append({'id': 'y', 'kinds': ['a', 'b']})
    with pytest.raises(site_build.SchemaError, match='exactly one'):
        site_build.case_groups(site, [])
    site['case_groups'][1]['kinds'] = ['b', 'c']
    with pytest.raises(site_build.SchemaError, match='not a case kind'):
        site_build.case_groups(site, [])
    site['case_groups'][1]['kinds'] = ['b']
    out = site_build.case_groups(site, [{'kind': 'b', 'id': 1}, {'kind': 'a', 'id': 2}])
    assert [[c['id'] for c in g['cases']] for g in out] == [[2], [1]]


def test_full_case_list_starts_on_every_case(built):
    # Derek, 2026-11-28: with the highlights above it, the full list opens on all cases (it opened on our own
    # surviving finds from 2026-11-27, which repeated the highlights). Visitors can still filter.
    page = read('cases', 'index.html')
    allcases = page[page.index('id="all"'):]
    assert 'data-default=' not in allcases
    assert 'data-filter="verdict" hidden' in allcases and 'data-filter="origin"' in allcases
    assert 'data-filter="origin" hidden' not in allcases       # Derek, 2026-11-29: Status row hidden, old links still work


# ---- artist's impressions (site/art.py) ----
import art as site_art  # noqa: E402
import xml.dom.minidom  # noqa: E402


def load_case(folder):
    d = os.path.join(ROOT, 'cases', folder)
    return yaml.safe_load(open(os.path.join(d, 'case.yaml'), encoding='utf-8')), d


def test_every_case_page_has_a_labelled_artists_impression(built):
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        slug = c['number'].lower()
        html = read('cases', slug, 'index.html')
        assert '<img src="art.svg"' in html and "Artist's impression, not a photo." not in html, slug
        svg = read('cases', slug, 'art.svg')
        xml.dom.minidom.parseString(svg)                      # well-formed
        assert '<title>Artist&#x27;s impression of' in svg, slug    # the label travels with the image file
        assert '<script' not in svg and 'href=' not in svg    # self-contained: nothing fetched, nothing run


def test_picture_is_the_same_on_every_build():
    c, d = load_case('TTC-0007')
    assert site_art.render(copy.deepcopy(c), d)['svg'] == site_art.render(copy.deepcopy(c), d)['svg']


def test_picture_follows_the_verdict(built):
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        r = site_art.render(c, os.path.dirname(f))
        if c['verdict'] == 'convicted':       # show what it turned out to be, never the planet it is not
            assert r['scene'] != 'planet' and 'turned out to be' in r['caption'], c['id']
        if r['scene'] == 'planet':
            assert 'if it is a planet' in r['caption'] and 'imagined' in r['caption'], c['id']
            assert ('if it is there' in r['svg']) == (c['verdict'] not in ('strong', 'survives')), c['id']    # a lead says so in the picture
            assert 'Solar System' in r['svg'] and 'AGAINST EARTH' in r['svg'], c['id']
            assert 'ORBITS, TO THE SAME SCALE' in r['svg'] and 'Mercury' in r['svg'] and 'star-widths' in r['caption'], c['id']
            assert ('still an unconfirmed signal' in r['caption']) == (c['verdict'] == 'lead'), c['id']
            assert ('weak candidate' in r['caption']) == (c['verdict'] == 'weak'), c['id']


def test_ruled_out_case_cannot_be_drawn_as_a_planet():
    # go-red: forcing the planet scene on a ruled-out case must stop the build
    c, d = load_case('TTC-0016')
    site_art.render(copy.deepcopy(c), d)
    c['art'] = {'scene': 'planet'}
    with pytest.raises(site_art.ArtError, match='ruled-out'):
        site_art.render(c, d)


@pytest.mark.parametrize('block', [
    {'scene': 'comet'},
    {'stars': [{'teff': 6000}]},                                   # numbers with no source
    {'stars': [{'teff': 60}], 'source': 'REPORT.md'},              # not a temperature
    {'stars': [{'teff': 6000, 'colour': 'blue'}], 'source': 'REPORT.md'},
    {'stars': [], 'source': 'REPORT.md'},
    {'scene': 'quad', 'stars': [{'teff': 6000}] * 3, 'source': 'REPORT.md'},
    {'scene': 'pair', 'stars': [{'teff': 6000}] * 4, 'source': 'REPORT.md'},
], ids=['unknown scene', 'no source', 'bad teff', 'unknown key', 'no stars', 'quad needs four', 'four only for quad'])
def test_broken_art_block_is_rejected(block):
    c, d = load_case('TTC-0003')
    c['art'] = block
    with pytest.raises(site_art.ArtError):
        site_art.render(c, d)


def test_third_star_seen_in_spectra_is_not_called_unseen():
    # A known triple whose third star's lines were seen in a spectrum must not be captioned "not seen".
    c, d = load_case('TTC-0003')
    stars = [{'teff': 6000, 'mass': 1.1, 'radius': 1.1}, {'teff': 5000, 'mass': 0.8, 'radius': 0.8}]
    c['art'] = {'scene': 'triple', 'stars': stars + [{'teff': 4500, 'mass': 0.7, 'radius': 0.7}], 'source': 'REPORT.md'}
    seen = site_art.render(copy.deepcopy(c), d)
    assert 'seen in spectra' in seen['svg'] and 'has not been seen' not in seen['caption']
    c['art']['stars'][2]['unseen'] = True
    unseen = site_art.render(copy.deepcopy(c), d)
    assert 'not seen directly' in unseen['svg'] and 'has not been seen' in unseen['caption']


def test_star_colour_and_dot_come_from_the_numbers(tmp_path):
    # cooler stars are redder
    cool, sun, hot = (site_art.star_rgb(t) for t in (3000, 5772, 7500))
    assert cool[2] < sun[2] < hot[2] and cool[0] >= hot[0]
    # the picture must move when the star's numbers do: same case, a different star.json
    c, d = load_case('TTC-0013')
    base = site_art.render(copy.deepcopy(c), d)
    star = json.load(open(os.path.join(d, 'data', 'star.json'), encoding='utf-8'))
    star['inputs']['Teff'] = '3200+-100'
    star['R_sun'] = [x * 2 for x in star['R_sun']]
    (tmp_path / 'data').mkdir()
    (tmp_path / 'data' / 'star.json').write_text(json.dumps(star))
    moved = site_art.render(copy.deepcopy(c), str(tmp_path))
    assert moved['svg'] != base['svg'] and '4,860 K' in base['caption'] and '3,200 K' in moved['caption']
    dot = lambda r: float(re.search(r'<circle cx="[\d.]+" cy="[\d.]+" r="([\d.]+)" fill="#06070c"/>', r['svg']).group(1))
    assert dot(moved) < dot(base)          # the same candidate against a star twice the size is a smaller dot
    # and the dot is to scale: 1.64 Earth radii against 0.695 Sun radii
    rs = site_art.star_px(0.6954411885316705)
    assert dot(base) == pytest.approx(rs * 1.64 * site_art.REARTH_RSUN / 0.6954411885316705, abs=0.06)


def test_case_with_no_star_numbers_still_gets_an_honest_picture():
    c, d = load_case('TTC-0019')      # a triple-star lead with no temperatures in its facts
    assert 'art' not in c
    r = site_art.render(c, None)
    assert 'have not been measured' in r['caption'] and 'guess' in r['caption']
    xml.dom.minidom.parseString(r['svg'])


def test_star_numbers_in_art_yaml_reach_the_picture(built):
    extra = yaml.safe_load(open(os.path.join(ROOT, 'site', 'content', 'art.yaml'), encoding='utf-8'))
    assert 'TIC 64143368' in extra
    assert '6,170 K and 5,850 K' in read('cases', 'ttc-0003', 'index.html')
    for k, v in extra.items():      # every entry names a real file in its case folder
        assert os.path.exists(os.path.join(ROOT, 'cases', site_build.case_folders()[k], v['source'])), k
def test_home_shows_stars_per_day_from_the_search_log(built):
    runs = yaml.safe_load(open(os.path.join(site_build.HERE, 'content', 'runs.yaml')))
    pace = site_build.search_pace(runs)
    home = read('index.html')
    assert f'~{pace["per_day"]:,}' in home and f'{pace["stars"]:,} in {pace["searches"]}' in home
    assert 'false positives</span>' not in home


def test_stars_per_day_counts_only_light_curve_searches():
    runs = [{'date': '2026-11-24', 'funnel': [{'label': 'Stars searched', 'n': 300}]},
            {'date': '2026-11-26', 'funnel': [{'label': 'Eclipsing binaries timed', 'n': 600}]},
            {'date': '2026-11-27', 'funnel': [{'label': 'Claims checked', 'n': 5000}]},
            {'date': '2026-11-27', 'funnel': [{'label': 'Stars searched upside down', 'n': 5000}]}]
    pace = site_build.search_pace(runs)
    assert (pace['stars'], pace['days'], pace['searches'], pace['per_day']) == (900, 3, 2, 300)


def test_prepared_star_lists_do_not_count_as_stars_searched():
    # Go-red: TTS-0058 and TTS-0059 are the same 57,165-star Gaia DR4 list, made ready but not yet
    # searched; counted as searched they put 177,119 on the homepage on 28 Nov 2026.
    runs = [{'date': '2026-11-24', 'funnel': [{'label': 'Stars searched', 'n': 300}]},
            {'date': '2026-11-28', 'status': 'prepared', 'funnel': [{'label': 'Stars listed', 'n': 57165}]},
            {'date': '2026-11-28', 'status': 'prepared', 'funnel': [{'label': 'Stars searched', 'n': 57165}]},
            {'date': '2026-11-25', 'funnel': [{'label': 'Stars searched', 'n': 600}]}]
    assert [r['funnel'][0]['n'] for r in site_build.searched_runs(runs)] == [300, 600]
    pace = site_build.search_pace(runs)
    assert (pace['stars'], pace['days'], pace['searches']) == (900, 2, 2)


def test_a_star_list_without_status_prepared_stops_the_build():
    run = yaml.safe_load(open(os.path.join(site_build.HERE, 'content', 'runs.yaml')))
    listed = [r for r in run if r['funnel'][0]['label'] == 'Stars listed']
    assert listed and all(r.get('status') == 'prepared' for r in listed)
    bad = dict(listed[0]); bad.pop('status')
    with pytest.raises(site_build.SchemaError, match='status: prepared'):
        site_build.check_run_schema([bad])


def test_home_headline_and_pace_count_the_same_stars(built):
    runs = yaml.safe_load(open(os.path.join(site_build.HERE, 'content', 'runs.yaml')))
    rows = site_build.searched_runs(runs)
    stars = sum(r['funnel'][0]['n'] for r in rows)
    assert stars == site_build.search_pace(runs)['stars']
    assert all(r.get('status', 'done') != 'prepared' for r in rows)
    home = read('index.html')
    assert f'<b>{stars:,}</b><span>stars searched in {len(rows)} light-curve searches' in home
    assert f'{stars:,} in {len(rows)} light-curve' in home


def test_home_lists_only_the_highlights(built):
    home = read('index.html')
    cases = [yaml.safe_load(open(f)) for f in glob.glob(os.path.join(site_build.ROOT, 'cases', '*', 'case.yaml'))]
    hl = [c for c in cases if c.get('highlight')]
    assert hl and '<h2>Highlights</h2>' in home and '<h2>Cases</h2>' not in home
    assert home.count('class="card hl hl2"') == len(hl)
    assert 'href="cases/"' in home                      # full list still one click away


def test_every_case_gets_a_short_card(built):
    # Derek, 2026-11-28: one card style for every case in the list. Derek, 2026-11-29 (option C): the Cases page
    # shows planets and star systems side by side as short cards: sky photo, name, the card's sentence.
    full = read('cases', 'index.html')
    listed = full[full.index('id="all"'):]
    n = len(glob.glob(os.path.join(site_build.ROOT, 'cases', '*', 'case.yaml')))
    assert listed.count('class="picbox row-pic" title="Sky photo"') == n and listed.count('class="row-why"') == n
    cards = listed[:listed.index('id="order"')]
    assert 'class="badge v-' not in cards                  # Derek, 2026-11-29: no status labels on the cards
    assert 'data-verdict="strong"' in cards               # ... but old ?verdict= links still work
    decoy = listed[listed.rindex('<li', 0, listed.index('>Decoy<')):]
    decoy = decoy[:decoy.index('</li>')]
    assert 'Planet probability' not in decoy and 'data-kind="impostor"' in decoy
    assert ' hidden>' in decoy.split('\n')[0]            # Derek, 2026-11-29: ruled-out cases hidden from the list...
    assert 'href="?verdict=convicted"' in full            # ... one link away; their own pages stay
    # Derek, 2026-11-29: each card shows its interest score as a full-width bar with the number and an (i)
    assert cards.count('class="interest"') == n and cards.count('class="ibar" style="--w: 100.0%"') >= 1
    assert cards.count('aria-label="What the interest score means"') == n
    assert 'class="kind k-' not in cards                  # Derek, 2026-11-29: no type titles on the cards


def test_card_numbers_keep_their_units():
    assert site_build.short_value('1.45 (1.36-1.57) Earth radii (author: 1.4 ± 0.1)') == '1.4 Earth radii'
    assert site_build.short_value('11.718161 ± 0.0001 days') == '11.7 days'


# ---- Data sources page (site/content/sources.yaml) ----

SOURCES = yaml.safe_load(open(os.path.join(ROOT, 'site', 'content', 'sources.yaml'), encoding='utf-8'))


def test_sources_page_is_built_and_linked(built):
    html = read('learn', 'data', 'index.html')
    for s in SOURCES['sources']:
        assert f'id="{s["id"]}"' in html, s['id']
    assert 'href="../../learn/data/"' in read('learn', 'vetting-tests', 'index.html')      # the tests page links it
    assert 'learn/data/#tess-pixels' in read('learn', 'vetting-tests', 'index.html')     # each test names its data


def test_every_toolkit_host_is_on_the_sources_page():
    claimed = {h for s in SOURCES['sources'] for h in s['hosts']}
    hosts = site_build.toolkit_hosts()
    assert hosts, 'found no web addresses in tools/: the scan is broken'
    assert set(hosts) <= claimed, set(hosts) - claimed


def _with_sources(monkeypatch, change):
    bad = copy.deepcopy(SOURCES)
    change(bad)
    real = site_build.load_yaml
    monkeypatch.setattr(site_build, 'load_yaml', lambda p: bad if p.endswith('sources.yaml') else real(p))


def _drop_host(d):
    for s in d['sources']:
        s['hosts'] = [h for h in s['hosts'] if h != 'ssp.imcce.fr']


def _unknown_test(d):
    d['sources'][0]['tests'].append('no_such_test')


def _unknown_role(d):
    d['sources'][0]['role'] = 'maybe'


def _orphan_test(d):
    for s in d['sources']:
        s['tests'] = [k for k in s['tests'] if k != 'asteroid']


def _missing_code(d):
    d['sources'][0]['code'] = 'tools/no_such_file.py'


@pytest.mark.parametrize('change,match', [
    (_drop_host, 'ssp.imcce.fr'),             # the toolkit downloads from an archive the page doesn't list
    (_unknown_test, 'no_such_test'),
    (_unknown_role, 'unknown role'),
    (_orphan_test, '"asteroid" uses no data source'),
    (_missing_code, 'not in the repository'),
])
def test_bad_sources_file_is_rejected(monkeypatch, change, match):
    _with_sources(monkeypatch, change)
    with pytest.raises(site_build.SchemaError, match=match):
        site_build.build()


def test_orbit_distance_strip_matches_keplers_law():
    c, d = load_case('TTC-0007')       # 11.718 days around a 0.137 Sun-mass, 0.166 Sun-radius star
    star = site_art.star_from_case(c, d)
    p = site_art.planet_from_case(c, star)
    assert p['a_au'] == pytest.approx(0.052, abs=0.002) and p['a_over_r'] == pytest.approx(67.4, rel=0.05)
    assert '34 star-widths' in site_art.render(c, d)['caption']
    assert site_art.fill_star({})['how']['teff'] == 'guess'
    two = {'facts': [{'label': 'Star', 'value': 'F-type, 6,100-6,500 K', 'source': 'x'}]}
    assert site_art.star_from_case(two, None)['teff'] == 6300      # a range is drawn at its middle


def test_code_names_show_next_to_the_catalogue_id(built):
    page = read('cases', 'ttc-0007', 'index.html')
    # The case page puts the code name in the heading and the catalogue id right under it (29 Nov 2026 layout).
    assert '<h1 class="casename"><span class="codename">Ember</span></h1>' in page
    assert '<dt>Catalogue IDs</dt><dd><a class="catid" href="https://mast.stsci.edu/' in page and '>TIC 38699429.01</a>' in page
    assert '<title>Ember (TIC 38699429.01)' in page
    for listing in (('cases', 'index.html'), ('index.html',)):
        assert '<span class="codename">Goliath</span>' in read(*listing)
    assert re.search(r'<span class="codename">Scorch</span></a></h3>\s*<span class="catid row-id">TOI-7900.01</span>',
                     read('cases', 'index.html'))                    # 29 Nov 2026: the id sits top right of the short card


def test_every_case_explains_its_code_name(built):
    # Derek, 28 Nov 2026: each case page says in one line why its code name fits.
    import yaml
    for f in sorted(glob.glob(os.path.join(ROOT, 'cases', 'TTC-*', 'case.yaml'))):
        c = yaml.safe_load(open(f))
        assert str(c.get('code_name_why', '')).strip(), f'{f}: add code_name_why'
    page = read('cases', 'ttc-0003', 'index.html')
    assert '<dt>Behind the name</dt><dd>Its eclipses first showed up hidden' in page    # a table row since 1 Dec 2026


def test_duplicate_code_name_is_rejected(monkeypatch):
    real = site_build.load_yaml

    def twin(path):
        c = real(path)
        if path.endswith(os.path.join('TTC-0023', 'case.yaml')):
            c['code_name'] = 'Ember'
        return c
    monkeypatch.setattr(site_build, 'load_yaml', twin)
    with pytest.raises(site_build.SchemaError, match='already used'):
        site_build.load_cases(site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml')), TESTS)
def test_old_desk_test_wording_in_the_verdict_log_is_explained(built):
    page = read('cases', 'ttc-0013', 'index.html')
    assert 'Survives every desk test' in page  # the record is left as written
    assert 'old name for a vetting test' in page
    assert 'old name for a vetting test' not in read('cases', 'ttc-0007', 'index.html')


def bump_version(c, date):
    """A test that changes a case's verdict also gives it the new major case version the build asks for."""
    last = c['versions'][-1]
    major, minor = (int(x) for x in last['version'].split('.'))
    num = f'{major + 1}.0' if c['verdict'] != last['verdict'] else f'{major}.{minor + 1}'
    c['versions'].append(dict(last, version=num, date=date, verdict=c['verdict'], why='test'))


# ---- tier ladder (27 Nov 2026): Strong candidate, Vetted, Weak candidate, Unconfirmed signal, Ruled out ----
def _load_with(monkeypatch, folder, **change):
    real = site_build.load_yaml

    def patched(path):
        c = real(path)
        if path.endswith(os.path.join(folder, 'case.yaml')):
            c.update(change)
            if 'verdict' in change:
                c['history'].append({'date': '2099-01-01', 'verdict': change['verdict'], 'why': 'test'})
                bump_version(c, '2099-01-01')
        return c
    monkeypatch.setattr(site_build, 'load_yaml', patched)
    return site_build.load_cases(site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml')), TESTS)


def test_strong_candidate_needs_fpp_under_the_bar(monkeypatch):
    # go-red: TIC 93622019's three runs give FPP 2.2-6.2%, so calling it strong must stop the build
    with pytest.raises(site_build.SchemaError, match='needs FPP under 1.5%'):
        _load_with(monkeypatch, 'TTC-0023', verdict='strong')


def test_strong_candidate_under_the_bar_is_accepted(monkeypatch):
    # TIC 38699429.01: mean of 20 runs 1.4% as computed (NFPP is shown but not judged)
    cases = _load_with(monkeypatch, 'TTC-0007', verdict='strong')
    assert next(c for c in cases if c['id'] == 'TIC 38699429')['verdict_info']['label'] == 'Strong candidate'


def test_ember_is_vetted_after_its_score_swung_with_the_data():
    # Derek, 28 Nov: Ember (TTC-0007) promoted to Strong from the corrected 20-run TRICERATOPS scores (mean FPP 1.44%).
    # Derek, 3 Dec ("When in doubt, downgrade"): back to Vetted, because the same calculator gives 10-21% on the
    # 2023 data (searches/TTS-0164). The Strong step stays in its history.
    c, _ = load_case('TTC-0007')
    assert c['verdict'] == 'survives' and c['history'][-1]['verdict'] == 'survives'
    assert any(h['verdict'] == 'strong' for h in c['history'])


@pytest.mark.parametrize('folder,verdict,match', [
    ('TTC-0023', 'weak', None),                              # all its tests pass or only note: not weak
    ('TTC-0008', 'survives', 'cannot show a failed'),         # fails the pixel test: not vetted
    ('TTC-0025', 'established', 'must be origin external'),   # our own find can't be a published known system
    ('TTC-0008', 'established', 'cannot show a failed'),      # a known system can't fail a check
])
def test_tier_needs_matching_test_results(folder, verdict, match):
    c, d = load_case(folder)
    c['verdict'] = verdict
    c['history'].append({'date': '2099-01-01', 'verdict': verdict, 'why': 'test'})
    bump_version(c, '2099-01-01')
    c.pop('highlight', None)
    c.setdefault('follow_up', [{'who': 'data', 'what': 'x'}])
    if verdict == 'weak':
        for t in c['tests']:
            if t['outcome'] in ('fail', 'caveat'):
                t['outcome'] = 'pass'
    with pytest.raises(site_build.SchemaError, match=match or 'weak candidate must show'):
        site_build.validate_case(c, os.path.join(d, 'case.yaml'), TESTS)


def test_quartet_is_a_known_system_off_the_ladder(built):
    # Derek, 29 Nov 2026: Quartet is a published, well-documented system, not ours and not a candidate.
    page = read('cases', 'ttc-0035', 'index.html')
    assert '<dd class="st v-established">Known system' in page and 'aria-current="step"' not in page
    tiers = read('learn', 'tiers', 'index.html')
    assert 'id="tier-established"' in tiers and tiers.index('Ruled out') < tiers.index('Off the ladder')


def test_tiers_page_lists_the_ladder_in_order(built):
    page = read('learn', 'tiers', 'index.html')
    names = ['Strong candidate', 'Vetted', 'Weak candidate', 'Unconfirmed signal', 'Ruled out']
    pos = [page.index(n) for n in names]
    assert pos == sorted(pos)
    assert '1.5%' in page and 'learn/tiers/' in read('learn', 'index.html')
    for old in ('>Survives<', '>Lead only<'):
        assert old not in read('cases', 'index.html')
    assert 'Weak candidate' in read('cases', 'ttc-0008', 'index.html')
    assert 'Weak candidate' in read('cases', 'ttc-0009', 'index.html')


# ---- case numbers, code names, verdict history, follow-up, score dates, AI note (27 Nov 2026) ----
@pytest.mark.parametrize('breaker', [
    lambda c: c.pop('number'),
    lambda c: c.update(number='TTC-12'),
    lambda c: c.update(number='TTC-2026-0001'),         # no dates in case numbers
    lambda c: c.update(number='TT-0016'),               # the old prefix (before 28 Nov 2026)
    lambda c: c.pop('code_name'),
    lambda c: c.pop('history'),
    lambda c: c.update(history=[{'date': '2026-11-26', 'verdict': 'lead', 'why': 'x'}]),   # must end on the verdict
    lambda c: c.update(history=[{'date': '2026-11-27', 'verdict': 'lead', 'why': 'x'},
                                {'date': '2026-11-26', 'verdict': 'convicted', 'why': 'y'}]),   # oldest first
    lambda c: c.update(history=[{'date': '2026-11-26', 'verdict': 'convicted'}]),         # needs why
    lambda c: c.update(verdict='lead', history=[{'date': '2026-11-26', 'verdict': 'lead', 'why': 'x'}]),  # no follow-up step
    lambda c: c.update(follow_up=[{'who': 'someone', 'what': 'x'}]),
])
def test_case_ids_history_and_follow_up_are_checked(breaker):
    c, path = good_case()
    c = copy.deepcopy(c)
    breaker(c)
    with pytest.raises(site_build.SchemaError):
        site_build.validate_case(c, path, TESTS)


def test_duplicate_case_number_is_rejected(monkeypatch):
    with pytest.raises(site_build.SchemaError, match='number "TTC-0007" is already used'):
        _load_with(monkeypatch, 'TTC-0023', number='TTC-0007')


def test_scores_without_a_date_are_rejected(monkeypatch):
    real = site_build.load_yaml

    def undated(path):
        c = real(path)
        if path.endswith(os.path.join('TTC-0023', 'case.yaml')):
            c.pop('scores_updated')
        return c
    monkeypatch.setattr(site_build, 'load_yaml', undated)
    with pytest.raises(site_build.SchemaError, match='scores_updated'):
        site_build.load_cases(site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml')), TESTS)


def test_every_case_has_an_id_and_the_helper_agrees():
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'site', 'tools', 'new_case_ids.py'), '--check'],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    nums = sorted(yaml.safe_load(open(f, encoding='utf-8'))['number'] for f in CASE_FILES)
    assert nums == [f'TTC-{i:04d}' for i in range(1, len(nums) + 1)]      # no gaps, no repeats


def test_new_case_gets_number_name_and_history(tmp_path, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location('nci', os.path.join(ROOT, 'site', 'tools', 'new_case_ids.py'))
    nci = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nci)
    for f in CASE_FILES[:2]:
        d = tmp_path / 'cases' / os.path.basename(os.path.dirname(f))
        d.mkdir(parents=True)
        (d / 'case.yaml').write_text(open(f, encoding='utf-8').read())
    new = tmp_path / 'cases' / 'TIC1'
    new.mkdir()
    (new / 'case.yaml').write_text('kind: impostor\nverdict: convicted\nfound: {date: 2026-12-01, run: x}\n')
    (tmp_path / 'CHANGELOG.md').write_text('# Changelog\n\n## v1.1\n\n## v1.0\n')   # tmp_path has no git tags
    monkeypatch.setattr(nci, 'ROOT', str(tmp_path))
    assert nci.main(check=True) == 1
    nci.main()
    c = yaml.safe_load((new / 'case.yaml').read_text())
    top = max(yaml.safe_load(open(f, encoding='utf-8'))['number'] for f in CASE_FILES[:2])
    assert c['number'] == f'TTC-{int(top[4:]) + 1:04d}'
    assert re.fullmatch(r'[A-Z][a-z]{2,15}', c['code_name'])
    assert c['history'][-1]['verdict'] == 'convicted'
    assert c['versions'] == [{'version': '1.0', 'date': datetime.date(2026, 12, 1), 'verdict': 'convicted',
                              'pipeline': 'v1.1', 'why': 'First version of the case.'}]
    assert nci.main(check=True) == 0


def test_case_page_shows_number_follow_up_history_and_score_date(built):
    page = read('cases', 'ttc-0007', 'index.html')
    assert 'TTC-0007' in page and 'Worth following up' in page and 'Verdict history' in page
    assert 'last updated 2026-12-04' in page
    assert 'Scored 2026-12-04' in read('index.html')          # on the full Highlights card
    assert 'AI agents run this work' in read('index.html')
    for f in CASE_FILES:                                     # every page, not only the flagship
        c = yaml.safe_load(open(f, encoding='utf-8'))
        p = read('cases', c['number'].lower(), 'index.html')
        assert c['number'] in p and 'Verdict history' in p and 'AI agents run this work' in p, c['id']
        assert ('Worth following up' in p) == (c['verdict'] != 'convicted' or bool(c.get('follow_up'))), c['id']


# ---- starter packages (27 Nov 2026) ----
def test_every_case_has_a_starter_package(built):
    import zipfile
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        slug = c['number'].lower()
        name = f'{c["number"]}-{c["code_name"]}-{c["id"].replace(" ", "")}.zip'
        assert f'href="{name}"' in read('cases', slug, 'index.html'), c['id']
        z = zipfile.ZipFile(os.path.join(site_build.OUT, 'cases', slug, name))
        names = z.namelist()
        top = name[:-4] + '/'
        readme = z.read(top + 'README.md').decode()
        assert readme.splitlines()[2].startswith('**Status: '), c['id']          # the result comes first
        assert 'not a confirmed planet' in readme and 'AI agents' in readme
        assert top + 'history.json' in names and top + 'case/case.yaml' in names
        assert not [n for n in names if '/paper/' in n or 'draft' in n.lower()], c['id']   # drafts never go out
        if c.get('scores_updated'):
            assert any(n.startswith(top + 'scores/') for n in names), c['id']


def test_starter_package_is_the_same_on_every_build():
    site = site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml'))
    cases = site_build.load_cases(site, TESTS)
    c = next(x for x in cases if x['id'] == 'TIC 38699429')
    assert site_build.starter_package(c, site)[1] == site_build.starter_package(c, site)[1]


def test_starter_package_refuses_an_email_address(tmp_path, monkeypatch):
    # go-red: a data file with an email address in it must stop the build instead of being published
    site = site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml'))
    c = next(x for x in site_build.load_cases(site, TESTS) if x['id'] == 'TIC 93622019')
    d = tmp_path / 'cases' / c['folder']
    d.mkdir(parents=True)
    (d / 'notes.md').write_text('contact someone@example.org')
    monkeypatch.setattr(site_build, 'ROOT', str(tmp_path))
    c = dict(c, tri=None)
    with pytest.raises(site_build.SchemaError, match='email address'):
        site_build.starter_package(c, site)


def test_learn_hub_links_every_topic_page(built):
    """The Learn hub is the one way into the explainer pages: every topic has a card with a reading time, a page,
    a way back to the hub, and the main menu has exactly Cases, Searches and Learn."""
    hub = read('learn', 'index.html')
    for g in site_build.LEARN:
        for t in g['topics']:
            if t.get('href'):
                assert t['href'] in hub
                continue
            assert f'href="{t["slug"]}/"' in hub.replace('href="../learn/', 'href="'), t['slug']
            page = read('learn', t['slug'], 'index.html')
            assert 'href="../../learn/"' in page and t['group'] in page
    assert re.search(r'<em>\d+ min read</em>', hub)
    nav = read('index.html').split('<nav aria-label="Main">')[1].split('</nav>')[0]
    assert re.findall(r'>([A-Za-z]+)</a>', nav) == ['Cases', 'Searches', 'Learn']


def test_old_explainer_addresses_forward(built):
    """Links to the old pages (README, other sites, old notes) still land on the right page and section."""
    for old, (to, _, anchors) in site_build.MOVED.items():
        page = read(old, 'index.html')
        assert 'location.replace' in page and to in page, old
        if not to.startswith('http'):
            assert os.path.exists(os.path.join(site_build.OUT, *to.split('#')[0].split('/'), 'index.html')), to
        for frag, dest in (anchors or {}).items():
            assert f'"{frag}": "{dest}"' in page, (old, frag)
    assert '"#matrix": "learn/test-grid/"' in read('falsification', 'index.html')


def test_every_animation_has_a_text_description(built):
    """Screen readers get a description of every canvas animation (the home page one was missing until 28 Nov)."""
    pages = [read('index.html')] + [read('learn', t['slug'], 'index.html') for g in site_build.LEARN for t in g['topics'] if not t.get('href')]
    for html in pages:
        for tag in re.findall(r'<canvas\b[^>]*>', html):
            assert 'role="img"' in tag and ('aria-label=' in tag or 'aria-labelledby=' in tag), tag


def test_earlier_work_is_linked(built):
    """Every case page has an "Earlier work on this star" section (28 Nov 2026). Carousel's earlier
    listings of its dips are linked by their ADS ids; a case we searched with no hit says so; and
    an A&A bibcode's '&' is written %26 so the link survives copying."""
    carousel = read('cases', 'ttc-0006', 'index.html')
    assert 'Earlier work on this star' in carousel
    assert 'ui.adsabs.harvard.edu/abs/2020MNRAS.499.4011C' in carousel and '2024AJ....167..203M' in carousel
    blank = read('cases', 'ttc-0021', 'index.html')
    assert 'We found no earlier paper' in blank
    for path in glob.glob(os.path.join(ROOT, 'cases', 'TTC-*', 'case.yaml')):
        c = yaml.safe_load(open(path, encoding='utf-8'))
        assert c.get('literature'), f'{path}: no literature block'
        for it in c['literature'].get('items', []):
            assert 'adsabs' not in it['url'] or '&' not in it['url'], f'{path}: write & as %26 in {it["url"]}'


def test_case_version_rules_accept_a_proper_bump():
    """A new score -> 1.1 with the same verdict; a verdict change -> 2.0 (docs/VERSIONING.md)."""
    c, path = good_case()
    c = copy.deepcopy(c)
    v0 = c['versions'][-1]
    c['scores_updated'] = '2099-01-01'
    c['versions'].append(dict(v0, version='1.1', date='2099-01-01', why='New score.'))
    site_build.validate_case(c, path, TESTS)
    c['history'].append({'date': '2099-01-02', 'verdict': 'lead', 'why': 'x'})
    c['verdict'] = 'lead'
    c['follow_up'] = [{'who': 'data', 'what': 'y'}]
    c['versions'].append(dict(v0, version='2.0', date='2099-01-02', verdict='lead', why='Verdict changed.'))
    site_build.validate_case(c, path, TESTS)


def test_method_versions_come_from_tags_changelog_and_the_next_one():
    got = site_build.load_pipelines(tags={'v1.0': '2026-11-28'}, changelog={'v1.0': 'x'})
    assert got == {'v1.0': {'released': '2026-11-28'}, 'v1.1': {'released': None}}
    assert site_build.load_pipelines(tags={}, changelog={}) == {'v1.0': {'released': None}}


def test_repo_changelog_parses_and_every_case_names_a_listed_method():
    known = site_build.load_pipelines()
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        assert c['versions'][-1]['pipeline'] in known, f


def test_case_page_shows_its_version_and_method(built):
    html = read('cases', 'ttc-0007', 'index.html')
    assert 'Case version 3.1' in html and 'scored with method' in html
    assert 'id="versions"' in html and '10.5281/zenodo.24621292' in html


def test_ember_case_version_matches_its_zenodo_record():
    """Ember (TTC-0007) was archived on Zenodo as record version 1.0 (DOI 10.5281/zenodo.24621292)."""
    c = yaml.safe_load(open(os.path.join(ROOT, 'cases', 'TTC-0007', 'case.yaml'), encoding='utf-8'))
    archived = [v for v in c['versions'] if v.get('doi') == '10.5281/zenodo.24621292']
    assert [v['version'] for v in archived] == ['1.0']


def test_zenodo_metadata_is_valid_and_has_no_email():
    meta = json.load(open(os.path.join(ROOT, '.zenodo.json'), encoding='utf-8'))
    assert meta['title'] and meta['creators'] and meta['license']
    assert 'version' not in meta          # Zenodo takes the version from the release tag
    assert not re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', json.dumps(meta))


# ---- Typed schema (site/case.schema.json) ----

def test_case_schema_is_a_valid_json_schema():
    jsonschema = pytest.importorskip('jsonschema')
    jsonschema.Draft202012Validator.check_schema(site_build.CASE_SCHEMA)


@pytest.mark.parametrize('path', CASE_FILES, ids=lambda p: os.path.basename(os.path.dirname(p)))
def test_every_case_file_matches_the_schema(path):
    assert site_build.schema_problems(yaml.safe_load(open(path, encoding='utf-8'))) == []


def test_schema_problems_name_the_field_and_the_fix():
    c, _ = good_case()
    c['tests'][2]['outcome'] = 'probably'
    c['follow_ups'] = []
    c['found']['date'] = '28 Nov'
    msgs = '\n'.join(site_build.schema_problems(c))
    assert "tests[2].outcome: 'probably' is not allowed; use one of pass, fail" in msgs
    assert "unknown field 'follow_ups'" in msgs
    assert 'found.date' in msgs and 'YYYY-MM-DD' in msgs


def test_build_lists_come_from_the_schema():
    d = site_build.CASE_SCHEMA['$defs']
    assert site_build.VERDICTS == tuple(d['verdict']['enum']) == ('strong', 'survives', 'weak', 'lead', 'convicted', 'established')
    assert site_build.KINDS == tuple(d['kind']['enum'])
    assert site_build.OUTCOMES == tuple(d['outcome']['enum'])
    import art as artlib
    assert tuple(site_build.CASE_SCHEMA['properties']['art']['properties']['scene']['enum']) == artlib.SCENES


def test_every_schema_field_is_documented():
    readme = open(os.path.join(ROOT, 'site', 'README.md'), encoding='utf-8').read()
    missing = [k for k in site_build.CASE_SCHEMA['properties'] if not re.search(rf'(^|\s|`){k}:', readme, re.M)]
    assert missing == [], f'site/README.md does not document {missing}'
# ---- Predictions: dated expectations (site/README.md, "Predictions") ----
import datetime  # noqa: E402

PRED = {'id': 'P1', 'made': '2026-11-28', 'check_by': '2026-12-02', 'when': '2 Dec 2026', 'claim': 'Something happens.',
        'who': 'data', 'how': 'Look at it.', 'basis': 'a fit', 'blind': 'full'}
TODAY = datetime.date(2026, 11, 28)


def _pred_errors(preds, today=TODAY):
    errs = []
    site_build.validate_predictions(preds, lambda ok, msg: ok or errs.append(msg), today=today)
    return errs


def test_case_page_lists_its_predictions(built):
    n = 0
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        for p in c.get('predictions') or []:
            n += 1
            assert f'id="{c["number"].lower()}-{p["id"].lower()}"' in read('cases', c['number'].lower(), 'index.html')
    assert n >= 1


def test_good_prediction_passes():
    assert _pred_errors([PRED]) == []


@pytest.mark.parametrize('change, words', [
    ({'made': '2026-12-01'}, 'in the future'),
    ({'check_by': '2026-11-27'}, 'check_by must come after made'),
    ({'blind': 'partial'}, 'blind_note'),
    ({'blind': 'maybe'}, 'blind must be'),
    ({'claim': ''}, 'needs claim'),
    ({'status': 'confirmed'}, 'needs checked'),
    ({'status': 'pending', 'outcome': 'It happened.'}, 'pending but has a result'),
    ({'status': 'confirmed', 'checked': '2026-11-28', 'outcome': 'It happened.'}, 'outcome_source'),
    ({'first_stated': {'date': '2026-11-29', 'source': 'x.md'}}, 'first_stated is after made'),
    ({'id': 'one'}, 'needs id'),
])
def test_bad_prediction_is_rejected(change, words):
    errs = _pred_errors([{**PRED, **change}])
    assert any(words in e for e in errs), errs


def test_settled_prediction_is_shown_with_its_result():
    p = {**PRED, 'status': 'missed', 'checked': '2026-11-28', 'outcome': 'It did not.', 'outcome_source': 'x.json'}
    assert _pred_errors([p]) == []
    v = site_build.pred_view(p, {'number': 'TTC-0001'}, today=TODAY)
    assert v['label'] == 'Did not come true'
    due = site_build.pred_view(PRED, {'number': 'TTC-0001'}, today=datetime.date(2026, 12, 3))
    assert due['shown'] == 'due'          # past its date and unchecked: due, never a pass


# ---- Typed schema for searches (site/search.schema.json) and provenance (site/provenance.schema.json) ----

RUNS_PATH = os.path.join(ROOT, 'site', 'content', 'runs.yaml')


def _runs():
    return yaml.safe_load(open(RUNS_PATH, encoding='utf-8'))


def test_search_and_provenance_schemas_are_valid_json_schemas():
    jsonschema = pytest.importorskip('jsonschema')
    jsonschema.Draft202012Validator.check_schema(site_build.SEARCH_SCHEMA)
    jsonschema.Draft202012Validator.check_schema(site_build.PROVENANCE_SCHEMA)


def test_every_search_matches_the_schema():
    runs = _runs()
    site_build.check_run_schema(runs)
    site_build.check_run_paths(runs)


def test_every_provenance_file_matches_the_schema():
    assert site_build.provenance_problems() == []


def test_search_schema_names_the_field_and_the_fix():
    pytest.importorskip('jsonschema')
    r = copy.deepcopy(_runs()[0])
    r['kind'] = 'comets'
    r['funnel'][0]['n'] = 'many'
    r['funnel'].append({'label': 'New leads (third stars', 'n': 2, 'not planets)': None})   # an unquoted comma in YAML
    r['date'] = '24 Nov'
    r['finished'] = '2026-11-24'
    with pytest.raises(site_build.SchemaError) as e:
        site_build.check_run_schema([r])
    msg = str(e.value)
    assert "kind: 'comets' is not allowed; use one of planets, stars" in msg
    assert 'funnel[0].n' in msg and "unknown field 'not planets)'" in msg and 'quote a label' in msg
    assert 'date' in msg and 'YYYY-MM-DD' in msg and "unknown field 'finished'" in msg
    r = copy.deepcopy(_runs()[0]); del r['completeness']
    with pytest.raises(site_build.SchemaError, match='missing required field "completeness"'):
        site_build.check_run_schema([r])


def test_search_paths_must_exist_and_claim_their_own_folder(tmp_path):
    (tmp_path / 'searches' / 'TTS-0001').mkdir(parents=True)
    (tmp_path / 'cases' / 'TTC-0001').mkdir(parents=True)
    r = {'id': 'x', 'number': 'TTS-0001', 'source': 'searches/TTS-0002/'}
    with pytest.raises(site_build.SchemaError, match='does not exist'):
        site_build.check_run_paths([r], str(tmp_path))
    r['source'] = 'cases/TTC-0001/'
    with pytest.raises(site_build.SchemaError, match='its folder searches/TTS-0001/ must be its source'):
        site_build.check_run_paths([r], str(tmp_path))
    r['folders'] = ['searches/TTS-0001/']
    site_build.check_run_paths([r], str(tmp_path))


def test_provenance_check_fails_on_bad_files(tmp_path):
    import provenance
    good = provenance.record(model='claude-opus-5-5')
    d = tmp_path / 'searches' / 'TTS-0099'
    d.mkdir(parents=True)
    assert site_build.provenance_problems(str(tmp_path)) == ['searches/TTS-0099/: no provenance.json (write it with tools/provenance.py)']
    (d / 'provenance.json').write_text(json.dumps(good))
    assert site_build.provenance_problems(str(tmp_path)) == []
    bad = dict(good, model='an AI assistant', git_dirty='no', inputs={'a.csv': 'abc'})
    del bad['utc']
    (d / 'provenance.json').write_text(json.dumps(bad))
    msgs = '\n'.join(site_build.provenance_problems(str(tmp_path)))
    assert 'missing required field "utc"' in msgs and 'git_dirty' in msgs and 'inputs.a.csv' in msgs
    assert "model 'an AI assistant' is not a model id" in msgs
    with pytest.raises(site_build.SchemaError):
        site_build.check_provenance(str(tmp_path))


def test_run_kinds_come_from_the_schema():
    assert site_build.RUN_KINDS == ('planets', 'stars')
    assert {r['kind'] for r in _runs()} <= set(site_build.RUN_KINDS)


def test_toolkit_run_entry_matches_the_search_schema():
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from transit import report
    e = report.run_entry('planet-run-9', 'Planet run 9', '2026-12-01', 'planets', '100 stars', 'Clean negative.',
                         [('Stars searched', 100), ('Passed the gates', 0)], 'Not measured.', 'searches/TTS-0099/',
                         number='TTS-0099')
    # the topic intro is written by hand from the intro the hunt posted (ops/hourly/RUNBOOK.md 1b), not by run_entry
    assert [m for m in site_build.schema_problems(e, site_build.SEARCH_SCHEMA)] == ['missing required field "intro"']
    e['intro'] = {'what': 'Small planets around red dwarfs.', 'why': 'They are common.', 'how': 'Repeating dips.'}
    assert site_build.schema_problems(e, site_build.SEARCH_SCHEMA) == []


def test_a_search_without_its_topic_intro_stops_the_build():
    # go-red (Derek, 30 Nov 2026): every search keeps the plain-language intro its hunt posted at the start
    pytest.importorskip('jsonschema')
    r = copy.deepcopy(_runs()[-1]); del r['intro']
    with pytest.raises(site_build.SchemaError, match='missing required field "intro"'):
        site_build.check_run_schema([r])
    r = copy.deepcopy(_runs()[-1]); del r['intro']['why']
    with pytest.raises(site_build.SchemaError, match='missing required field "why"'):
        site_build.check_run_schema([r])
    r = copy.deepcopy(_runs()[-1]); r['intro']['how'] = ''
    with pytest.raises(site_build.SchemaError, match='intro.how'):
        site_build.check_run_schema([r])


def test_search_page_opens_with_its_topic_intro(built):
    for r in _runs():
        page = read('searches', r['number'].lower(), 'index.html')
        about = page.index('id="about"')
        assert page.index('class="lede"') < about < page.index('What was searched'), r['number']
        for k in ('what', 'why', 'how'):
            words = ' '.join(r['intro'][k].split())
            assert str(markupsafe.escape(words)) in ' '.join(page.split()), (r['number'], k)


def test_every_search_field_is_documented():
    readme = open(os.path.join(ROOT, 'site', 'README.md'), encoding='utf-8').read()
    section = readme.split('### Searches (runs.yaml)')[1].split('\n## ')[0]
    fields = list(site_build.SEARCH_SCHEMA['properties']) + ['label', 'n', 'note']
    missing = [k for k in fields if not re.search(rf'(^|\s|`|{{){k}:', section, re.M)]
    assert missing == [], f'site/README.md "Searches" does not document {missing}'


def test_every_search_is_in_the_searches_readme():
    readme = open(os.path.join(ROOT, 'searches', 'README.md'), encoding='utf-8').read()
    missing = [r['number'] for r in _runs() if f'[`{r["number"]}/`]' not in readme]
    assert missing == [], f'searches/README.md has no row for {missing}'


def test_every_page_counts_views_once(built):
    """Derek asked for GoatCounter page counts (28 Nov): every page carries the snippet once, from base.html."""
    tag = '<script data-goatcounter="https://transit-trials.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
    pages = [p for p in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True)
             if 'http-equiv="refresh"' not in open(p, encoding='utf-8').read()   # redirect stubs are not page views
             and f'{os.sep}embed{os.sep}' not in p]   # bare players that other sites frame (cases/*/embed/): a frame is not a page view
    assert len(pages) > 20
    for page in pages:
        assert open(page, encoding='utf-8').read().count(tag) == 1, os.path.relpath(page, site_build.OUT)


def test_art_never_calls_a_sub_earth_bigger_than_earth():
    """Derek, 2026-11-28: Whisper (0.77 Earth radii) was captioned 'a bit bigger than Earth'."""
    import art
    assert 'smaller than Earth' in art.size_words('rocky', 0.77)
    assert 'size of Earth' in art.size_words('rocky', 1.0)
    assert 'bigger than Earth' in art.size_words('rocky', 1.5)
    assert art.size_words('giant', 11) == art.SIZE_WORDS['giant']
    # Derek, 29 Nov 2026 wording audit: 8.5 Earth radii (Solo) is Saturn-sized, 18 (Blaze) far bigger than Jupiter
    assert 'Saturn' in art.size_words('giant', 8.5)
    assert 'bigger than Jupiter' in art.size_words('giant', 13.9)
    assert 'much bigger than Jupiter' in art.size_words('giant', 18)


def test_known_star_cases_are_not_labelled_our_find(built):
    """Derek, 29 Nov 2026: a known star where we measured something first is not 'Our find'."""
    for slug in ('ttc-0002', 'ttc-0006', 'ttc-0028', 'ttc-0032'):
        page = read('cases', slug, 'index.html')
        assert 'Origin: Known star, our measurement' in page and 'Origin: Our find' not in page, slug
        assert 'Measured by' in page, slug


def test_site_never_claims_a_discovery(built):
    """Derek, 29 Nov 2026: never 'discovered' or 'discovery' in our own words (no follow-up observations).
    Literature entries and sources quote other people's titles, so they are skipped; folder names are not words."""
    word = re.compile(r'\bdiscover(?:ed|y|ies|s)?\b(?!-)', re.I)

    def strings(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in ('literature', 'sources'):
                    yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
        elif isinstance(o, str):
            yield o
    files = sorted(glob.glob(os.path.join(ROOT, 'cases', 'TTC-*', 'case.yaml')))
    files += sorted(glob.glob(os.path.join(ROOT, 'site', 'content', '*.yaml')))
    for f in files:
        with open(f, encoding='utf-8') as fh:
            for s in strings(yaml.safe_load(fh)):
                assert not word.search(s), (f, s[:120])
    for f in glob.glob(os.path.join(ROOT, 'site', 'templates', '*.html')):
        assert not word.search(open(f, encoding='utf-8').read()), f
    home = read('index.html')
    assert 'Hidden planets' not in home and 'not on any list' not in home


# ---- case page layout (Derek, 29 Nov 2026): plain summary first, everything else in "Dig deeper" drawers

PLAIN = os.path.join(ROOT, 'site', 'content', 'plain.yaml')


def plain_with(monkeypatch, change):
    real = site_build.load_yaml

    def patched(path):
        d = real(path)
        if os.path.abspath(path) == PLAIN:
            change(d)
        return d
    monkeypatch.setattr(site_build, 'load_yaml', patched)
    return lambda: site_build.load_cases(site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml')), TESTS)


@pytest.mark.parametrize('change, message', [
    (lambda d: d.pop('TTC-0007'), 'has no plain-language entry'),
    (lambda d: d.__setitem__('TTC-9999', d['TTC-0007']), 'is not a case number'),
    (lambda d: d['TTC-0007']['next'].pop(), 'next has'),
    (lambda d: d['TTC-0007'].__setitem__('settled', 'x'), 'needs change_mind'),
    (lambda d: d['TTC-0010'].pop('settled'), 'needs settled'),
    (lambda d: d['TTC-0007']['answers'].pop('here'), 'answers.here is missing'),
    (lambda d: d['TTC-0007'].__setitem__('glance', [['1', 'one']]), 'glance needs 2 to 4'),
    (lambda d: d['TTC-0007'].__setitem__('mood', 'x'), 'unknown keys'),
])
def test_plain_language_file_is_checked(monkeypatch, change, message):
    load = plain_with(monkeypatch, change)
    with pytest.raises(site_build.SchemaError, match=message):
        load()


def test_case_page_opens_with_a_facts_table_and_pictures(built):
    # Derek, 1 Dec 2026: the top of a case page is one table of rows (type, description, planet probability, ids,
    # status, searches, orbit, size, distance, star) beside the pictures; no ladder, no Updated row, no prev/next.
    page = read('cases', 'ttc-0007', 'index.html')
    hero = page[page.index('class="casehero"'):page.index('id="glance"')]
    order = ['<dt>Type</dt><dd>Planet candidate', '<dt>Description</dt>', '<dt>Planet probability</dt>',
             '<dt>Transit Trials Case ID</dt><dd>TTC-0007', '<dt>Behind the name</dt>', '<dt>Catalogue IDs</dt>',
             '<dt>Status</dt>', '<dt>Origin</dt>', '<dt>Found by</dt>', '<dt>Orbit</dt><dd>11.7 days', '<dt>Size</dt>',
             '<dt>Distance</dt>', '<dt>Star</dt><dd>M5 red dwarf']
    at = [hero.index(s) for s in order]
    assert at == sorted(at), order
    for s in ('Vetted', 'Data archived', 'TIC 38699429.01', 'Gaia DR3 4676612253064169344',
              'data-pic="sky"', 'data-pic="tess"', 'TRICERATOPS', 'What this status means'):
        assert s in hero, s
    for gone in ('<dt>Updated</dt>', 'How sure are we?', 'aria-current="step"', 'class="eyebrow"', 'class="codewhy"'):
        assert gone not in hero, gone
    assert 'aria-label="Other cases"' not in page and 'Page views are counted' not in page


def test_case_page_table_rows_follow_the_case_kind(built):
    # a star system names its own orbits; a ruled-out case has no planet probability
    trinity = read('cases', 'ttc-0005', 'index.html')
    assert '<dt>The pair circles every</dt>' in trinity and '<dt>Orbit</dt>' not in trinity
    swing = read('cases', 'ttc-0010', 'index.html')
    assert '<dt>Planet probability</dt>' not in swing and '<dt>Status</dt>' in swing


def test_every_case_with_a_tic_has_its_gaia_dr3_id(built):
    # the Catalogue IDs row; ids come from content/catalogue-ids.yaml (lc.gaia_for_tic, never the TIC's DR2 column)
    ids = site_build.load_catalogue_ids()
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        if str(c['id']).startswith('TIC '):
            assert c['number'] in ids, f'{c["number"]}: add its Gaia DR3 id to site/content/catalogue-ids.yaml'
            assert f'Gaia DR3 {ids[c["number"]]}' in read('cases', c['number'].lower(), 'index.html')


def test_bad_catalogue_id_is_rejected(tmp_path):
    p = tmp_path / 'ids.yaml'
    p.write_text('TTC-0007: not-a-number\n')
    with pytest.raises(site_build.SchemaError):
        site_build.load_catalogue_ids(str(p))


def test_transit_player_can_be_scrubbed_by_dragging():
    js = open(os.path.join(ROOT, 'site', 'static', 'transit.js'), encoding='utf-8').read()
    assert "'pointerdown'" in js and "'pointermove'" in js and 'function seek' in js


def test_case_page_keeps_every_old_section_address(built):
    # Old links into a case page (#fpp, #literature ...) must still land on something.
    page = read('cases', 'ttc-0007', 'index.html')
    for anchor in ('fpp', 'literature', 'origin', 'history', 'versions', 'download', 'see', 'maybe', 'predictions',
                   'follow-up', 'worth-following-up', 'tests', 'measurements', 'odds', 'star', 'sources', 'record', 'log'):
        assert f'id="{anchor}"' in page, anchor
    for tile in re.findall(r'data-open="([a-z]+)" aria-controls', page):
        assert f'<section class="drawer" id="{tile}"' in page, tile


def test_case_page_loses_no_source_link(built):
    # Every literature and source link in case.yaml still appears on the page.
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        page = read('cases', c['number'].lower(), 'index.html')
        urls = [s['url'] for s in (c.get('literature') or {}).get('items') or []] + [s['url'] for s in c.get('sources') or []]
        for u in urls:
            assert f'href="{u}"'.replace('&', '&amp;') in page, (c['number'], u)


def test_ruled_out_case_says_what_settled_it(built):
    page = read('cases', 'ttc-0010', 'index.html')
    assert 'What settled it' in page and 'What would change our mind' not in page
    assert 'the case was closed on 26 Nov 2026' in page
    # the failed question comes first
    first = re.search(r'<details class="question m-(\w+)"', page).group(1)
    assert first == 'fail'


def test_unseen_stars_in_the_artwork_are_not_dashed(built):
    # Derek does not like dashed outlines: the unseen companion is drawn faint with a solid ring.
    art = read('cases', 'ttc-0010', 'art.svg')
    assert 'stroke-dasharray="7 7"' not in art


def test_repeated_test_needs_a_label(monkeypatch):
    # Derek, 29 Nov 2026: several rows all called "Physically possible?" could not be told apart.
    real = site_build.load_yaml

    def unlabelled(path):
        c = real(path)
        if path.endswith(os.path.join('TTC-0006', 'case.yaml')):
            for t in c['tests']:
                t.pop('label', None)
        return c
    monkeypatch.setattr(site_build, 'load_yaml', unlabelled)
    with pytest.raises(site_build.SchemaError, match='short label'):
        site_build.load_cases(site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml')), TESTS)


def test_repeated_tests_show_their_labels(built):
    page = read('cases', 'ttc-0006', 'index.html')
    assert 'Physically possible?<small>Predicts the future</small>' in page


def _runs_with_slugs():
    runs = copy.deepcopy(site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'runs.yaml')))   # load_yaml is cached
    site_build.check_run_numbers(runs)     # adds each run's page slug
    return runs


def test_case_header_links_the_search_that_found_it(built):
    # Derek, 29 Nov 2026: every case page names and links its search number (TTS-NNNN) in the header
    for f in CASE_FILES:
        c = yaml.safe_load(open(f, encoding='utf-8'))
        run = next(r for r in _runs_with_slugs() if r['id'] == c['found']['run'])
        page = read('cases', c['number'].lower(), 'index.html')
        head = page.split('class="idtable"', 1)[1].split('</dl>', 1)[0]
        assert f'searches/{run["number"].lower()}/">{run["number"]}</a>' in head, c['number']
    ember = read('cases', 'ttc-0007', 'index.html')
    assert '<dt>Found by</dt>' in ember and 'TTS-0003' in ember and 'searches/tts-0023/">TTS-0023</a>' in ember
    scorch = read('cases', 'ttc-0011', 'index.html')   # a NASA candidate: we tested it, we did not find it
    assert '<dt>Tested by</dt>' in scorch and '<dt>Found by</dt>' not in scorch


def test_case_pointing_at_an_unknown_search_is_rejected(monkeypatch):
    # go-red: a case.yaml path to a search number with no run in runs.yaml stops the build
    runs = _runs_with_slugs()
    case = {'id': 'TIC 1', 'folder': 'TTC-0007', 'origin': 'own',
            'run': next(r for r in runs if r['number'] == 'TTS-0003'), 'found': {'run': 'planet-run-1'}}
    real_open = open
    monkeypatch.setattr('builtins.open', lambda p, *a, **k: __import__('io').StringIO('see searches/TTS-9999/x')
                        if str(p).endswith('case.yaml') else real_open(p, *a, **k))
    with pytest.raises(site_build.SchemaError, match='TTS-9999'):
        site_build.link_case_searches([case], runs)
    case['run'] = dict(case['run'], number=None)
    with pytest.raises(site_build.SchemaError, match='no search number'):
        site_build.link_case_searches([case], runs)


def test_searches_list_is_not_laid_out_as_case_tiles():
    """The Searches list (.glance table) once picked up the case page's 'At a glance' tile grid because both
    used the class 'glance': on phones each search became a half-width column (Derek, 29 Nov 2026).
    The case-page tiles now have their own class, and no bare .glance rule may set a grid."""
    css = open(os.path.join(ROOT, 'site', 'static', 'style.css')).read()
    for m in re.finditer(r'(^|[}\s,])\.glance\s*(>\s*\w+\s*)?\{([^}]*)\}', css):
        assert 'grid' not in m.group(3), 'a bare .glance rule sets a grid; it would reshape the Searches list'
    assert 'class="glance-tiles"' in open(os.path.join(ROOT, 'site', 'templates', 'case.html')).read()


def test_case_filters_live_in_the_address(built):
    # Derek, 2026-11-29: the Cases page's order and filters are kept in the address (?sort=...&verdict=...) so a
    # reload or a shared link shows the same view; replaceState, so clicks don't fill the back button's history.
    js = read('static', 'app.js')
    assert 'URLSearchParams(location.search)' in js and 'history.replaceState' in js
    assert 'history.pushState' not in js
    page = read('cases', 'index.html')
    allcases = page[page.index('id="all"'):]
    # every filter and order value must survive a trip through the address unchanged
    import re as _re
    for v in _re.findall(r'class="chip"[^>]*data-value="([^"]*)"', allcases):
        assert _re.fullmatch(r'[a-z0-9-]*', v), v
        assert v != 'all', 'the value "all" is reserved for the address'


# ---- the site does not name Derek, credits included (29 Nov 2026)

def _visible_text(path):
    """What a reader can see on a built file: page text plus tooltips and alt text; scripts and styles left out.
    Web addresses are dropped, so github.com/derek/... and derek.io links are not mentions."""
    from html.parser import HTMLParser
    raw = open(path, encoding='utf-8', errors='ignore').read()
    if not path.endswith('.html'):
        return re.sub(r'https?://\S+', ' ', raw)

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.parts, self.skip = [], 0

        def handle_starttag(self, tag, attrs):
            if tag in ('script', 'style'):
                self.skip += 1
            self.parts += [v for k, v in attrs if v and k in ('title', 'alt', 'aria-label', 'content', 'placeholder')]

        def handle_endtag(self, tag):
            if tag in ('script', 'style'):
                self.skip -= 1

        def handle_data(self, d):
            if not self.skip:
                self.parts.append(d)
    p = P()
    p.feed(raw)
    return re.sub(r'https?://\S+', ' ', re.sub(r'\s+', ' ', ' '.join(p.parts)))


def _derek_mentions(out):
    found = []
    for path in glob.glob(os.path.join(out, '**', '*'), recursive=True):
        if not path.endswith(('.html', '.js', '.json', '.txt', '.xml', '.svg', '.css')):
            continue
        text = _visible_text(path)
        for m in re.finditer(r'.{0,60}\bderek\b.{0,60}', text, re.I):
            found.append((os.path.relpath(path, out), m.group(0)))
    return found


def test_site_does_not_name_derek(built):
    """Derek, 29 Nov 2026: the site does not name Derek, not even as a credit. Links to github.com/derek and
    derek.io are addresses, not mentions. Rules about approvals say "the project lead"."""
    assert _derek_mentions(site_build.OUT) == []
    page = read('learn', 'index.html')
    assert 'only after the project lead approves' in page


def test_derek_mention_is_caught(tmp_path):
    (tmp_path / 'index.html').write_text('<p>Made here.</p><a href="https://github.com/derek/x">code</a>'
                                         '<p>Nothing is sent without Derek\'s go-ahead.</p>', encoding='utf-8')
    (tmp_path / 'a.js').write_text('// (Derek, 29 Nov)', encoding='utf-8')
    found = _derek_mentions(str(tmp_path))
    assert sorted(f for f, _ in found) == ['a.js', 'index.html']
    assert all('github' not in s.lower() for _, s in found)
    assert any("go-ahead" in s for _, s in found)


# ---- Spot the planet game (Derek, 29 Nov 2026: a guessing game in the Learn section) ----

SPOT = os.path.join(ROOT, 'site', 'content', 'spot-game.yaml')


def test_spot_game_page(built):
    page = read('learn', 'spot-the-planet', 'index.html')
    hub = read('learn', 'index.html')
    assert 'learn/spot-the-planet/' in hub or 'spot-the-planet/' in hub
    words = yaml.safe_load(open(SPOT, encoding='utf-8'))
    n = len(words['rounds'])
    assert page.count('class="card spotround"') == n
    assert page.count('<summary>Show a hint</summary>') == n
    assert page.count('data-answer="planet"') + page.count('data-answer="impostor"') == n
    assert '{' not in re.sub(r'<(script|style|svg)\b.*?</\1>', '', page.split('<main', 1)[1], flags=re.S)  # every number filled in
    # the guess comes before the answer: no chart title or caption names the answer
    for r in re.findall(r'<svg class="chart".*?</svg>', page, re.S):
        assert not re.search(r'planet|binary|impostor|fake|neighbour', r, re.I)
    for bad in ('validated', 'discovered'):
        assert bad not in page.lower()


def spot_with(monkeypatch, change):
    real = site_build.load_yaml

    def patched(path):
        d = real(path)
        if os.path.abspath(path) == SPOT:
            change(d)
        return d
    monkeypatch.setattr(site_build, 'load_yaml', patched)
    return lambda: site_build.load_spot_game(TESTS)


@pytest.mark.parametrize('change, message', [
    (lambda d: d['rounds'][0].__setitem__('answer', 'impostor'), 'but its source says planet'),   # HAT-P-11 b is a known planet
    (lambda d: d['rounds'][1].__setitem__('answer', 'planet'), 'but its source says impostor'),
    (lambda d: d['rounds'][4].__setitem__('answer', 'impostor'), 'but its source says planet'),   # planted fakes count as planets
    (lambda d: d['rounds'][0].__setitem__('text', 'It is {deepness} deep'), 'unknown number'),
    (lambda d: d['rounds'][0].__setitem__('test', 'vibes'), 'not a key in tests.yaml'),
    (lambda d: d['rounds'].pop(), 'one for one'),
    (lambda d: d['rounds'][0].__setitem__('mood', 'x'), 'unknown keys'),
    (lambda d: d['rounds'][0].pop('hint'), 'needs a hint'),
])
def test_spot_game_file_is_checked(monkeypatch, change, message):
    load = spot_with(monkeypatch, change)
    with pytest.raises(site_build.SchemaError, match=message):
        load()


def test_cases_page_map_places_every_case_around_the_sun(built):
    # 29 Nov 2026: a 3D map at the bottom of the Cases page shows where each case is, with the Sun at the centre.
    # Every case on the page needs a Gaia row in site/content/case-map.json (site/tools/make_case_map.py).
    full = read('cases', 'index.html')
    m = re.search(r'<script type="application/json" id="starmap-data">(.*?)</script>', full, re.S)
    assert m and 'starmap.js' in full
    data = json.loads(m.group(1))
    assert data['missing'] == []
    listed = len(re.findall(r'<li class="card caserow casecard"[^>]*data-verdict="(?!convicted)', full))
    assert len(data['stars']) == listed                              # the same cases the list shows (ruled out hidden)
    for s in data['stars']:
        assert s['g'] in ('planets', 'star-systems', 'odd-stars')
        r = sum(v * v for v in s['xyz']) ** 0.5
        assert abs(r - s['ly']) <= 1 + 0.001 * s['ly']             # placed at its own distance from the Sun
    ember = next(s for s in data['stars'] if s['name'] == 'Ember')
    assert 180 <= ember['ly'] <= 200                                  # 57.4 parsecs on its page = about 190 light-years


def test_cases_page_map_rejects_a_bad_parallax(monkeypatch, tmp_path):
    p = tmp_path / 'case-map.json'
    p.write_text(json.dumps({'cases': {'TTC-0007': {'ra': 1.0, 'dec': 2.0, 'parallax_mas': -0.5}}}))
    real = os.path.join
    monkeypatch.setattr(site_build.os.path, 'join', lambda *a: str(p) if a[-1] == 'case-map.json' else real(*a))
    case = {'verdict': 'survives', 'folder': 'TTC-0007', 'number': 'TTC-0007', 'code_name': 'Ember', 'id': 'TIC 38699429', 'slug': 'ttc-0007', 'kind_label': 'x'}
    with pytest.raises(site_build.SchemaError):
        site_build.case_map([{'id': 'planets', 'cases': [case]}])


# ---- Share cards (30 Nov 2026: links preview well when shared) ----

def _share_problems(out_dir):
    """Every page built from base.html must name a share card that exists, is 1200x630 and has an absolute address."""
    from PIL import Image
    problems = []
    for dirpath, _, files in os.walk(out_dir):
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(dirpath, f)
            html = open(path, encoding='utf-8').read()
            if 'noindex' in html:       # the moved-page stubs
                continue
            m = re.search(r'<meta property="og:image" content="([^"]*)"', html)
            if not m or not m.group(1).startswith('https://'):
                problems.append((path, 'no absolute og:image'))
                continue
            rel = m.group(1).split('/transit-trials/', 1)[1]
            card = os.path.join(out_dir, rel)
            if not os.path.exists(card) or Image.open(card).size != (1200, 630):
                problems.append((path, f'card {rel} missing or not 1200x630'))
            if 'name="twitter:card" content="summary_large_image"' not in html:
                problems.append((path, 'no twitter card'))
    return problems


def test_every_page_has_a_share_card(built):
    assert _share_problems(site_build.OUT) == []


def test_case_and_search_pages_use_their_own_card(built):
    for f in CASE_FILES:
        slug = yaml.safe_load(open(f, encoding='utf-8'))['number'].lower()
        assert f'https://derek.io/transit-trials/social/cases/{slug}.png' in read('cases', slug, 'index.html')
    assert 'social/default.png' in read('index.html')


def test_missing_share_card_is_caught(built, tmp_path):
    shutil.copytree(site_build.OUT, tmp_path / 'o')
    os.remove(tmp_path / 'o' / 'social' / 'default.png')
    assert any('default.png' in why for _, why in _share_problems(str(tmp_path / 'o')))


def test_stacked_movie_that_shows_the_dip_is_not_captioned_undetectable(built):
    # Outsize (TTC-0036): a 0.83% fade at 46 sigma, centred on the star, from only 3 transits (the tool needs 5)
    page = read('cases', 'ttc-0036', 'index.html')
    assert 'so the dip shows here' in page and 'no dip is detectable here' not in page


def test_case_pages_show_the_test_report(built):
    """Lighthouse-style report (1 Dec 2026): a segment per test, a spread for TRICERATOPS, and no test that could
    not be run drawn as a pass."""
    import re as _re
    page = read('cases', 'ttc-0007', 'index.html')
    assert 'class="report"' in page and 'class="rbar"' in page and 'rmean' in page
    gauge = _re.search(r'class="rgauge m-caveat".*?</a>', page, _re.S).group(0)
    assert gauge.count('class="o-unmeasured"') == 2          # Ember has 2 tests that could not be run
    assert _re.search(r'<b>6 of 11</b>', gauge)               # only real passes are counted (the 11th is ExoMiner, info)
    # ExoMiner++ sits under TRICERATOPS as its peer, information only (1 Dec 2026)
    ml = page[page.index('id="tri-range"'):]
    assert 'id="ml-opinion"' in ml and '0.49 out of 1' in ml and 'not used in the verdict' in ml


def test_first_sentence_keeps_the_numbers():
    assert site_build.first_sentence('Odd and even eclipses are equal. More text.') == 'Odd and even eclipses are equal.'
    assert site_build.first_sentence('Depth 0.5 ± 0.1 ppt (source: a.csv)') == 'Depth 0.5 ± 0.1 ppt'


def test_email_pattern_skips_package_versions():
    # a DIPLO provenance file says "transit@0.2.0"; that is a package version, not an email address
    assert not site_build.EMAIL.search('"code_version": "transit@0.2.0"')
    assert site_build.EMAIL.search('contact someone@example.org')
    assert site_build.EMAIL.search('a.b+c@mail.example.co.uk')


def test_system_sim_page_has_player_and_data():
    """TTC-0043's nested-orbits player: the page carries its mount point and the copied data file."""
    page = read('cases', 'ttc-0043', 'index.html')
    assert 'id="system-sim"' in page and 'system.js' in page
    data = json.loads(read('cases', 'ttc-0043', 'system-sim.json'))
    assert len(data['panels']) == 6 and len(data['stars']) == 7 and data['note']


def test_take_part_page_is_built_linked_and_names_nobody(built):
    # 6 Dec 2026 ("Get involved" page, citizen-astronomy options doc): reachable from every page's menu, gives the
    # paste-in DIPLO prompt, and like the rest of the site never names the project lead.
    html = read('get-involved', 'index.html')
    assert 'diplo guide' in html and 'pypi.org/project/diplo' in html
    assert 'Planet Hunters TESS' in html and 'Exoplanet Watch' in html
    assert 'Derek' not in html
    assert 'href="../get-involved/"' in read('cases', 'index.html')


def test_dimming_star_art_is_a_ring_of_haze_and_says_it_is_imagined():
    # Derek, 2026-12-10 (Veil): a zoomed-out star inside a tilted ring of haze, with depth (a far half behind the
    # star, a near half in front), and no background stars showing through the haze.
    d = os.path.join(ROOT, 'cases', 'TTC-0046')
    c = yaml.safe_load(open(os.path.join(d, 'case.yaml'), encoding='utf-8'))
    r = site_art.render(copy.deepcopy(c), d)
    assert r['scene'] == 'dust' and 'imagined' in r['caption'] and 'planet' not in r['caption']
    svg = r['svg']
    body = svg[svg.index('</defs>'):]
    masked = [m.start() for m in re.finditer(r'<rect [^>]*mask="url\(#r\d+\)"', body)]
    star = body.index('<circle', body.index('</g>'))    # the first circle after the star field is the star's glare
    assert len(masked) >= 6
    assert body.index('</g>') < masked[0] < star        # first the haze's footprint covers the background stars
    assert any(m < star for m in masked[1:]) and masked[-1] > star    # a far half behind the star, a near half in front
    assert 'stroke-dasharray' not in svg                # no dotted orbit line
    c['art'] = {'scene': 'dust', 'stars': [{'teff': 900}], 'source': 'x'}
    with pytest.raises(site_art.ArtError):              # go-red: a nonsense temperature is refused
        site_art.render(c, d)
