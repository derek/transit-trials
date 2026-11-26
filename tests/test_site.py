"""The website must build from the committed files, and its honesty rules must hold.

Needs only site/requirements.txt (Jinja2, Markdown, PyYAML); skipped if those are missing.
"""
import copy
import glob
import os
import re
import sys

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
        slug = c['id'].lower().replace(' ', '-')
        html = read('cases', slug, 'index.html')
        assert c['name'] in html and 'The tests' in html


def test_every_case_folder_has_a_case_file():
    for d in glob.glob(os.path.join(ROOT, 'cases', 'TIC*')):
        assert os.path.exists(os.path.join(d, 'case.yaml')), f'{d} has no case.yaml, so it has no page'


def test_every_search_folder_is_listed_in_runs():
    runs = yaml.safe_load(open(os.path.join(ROOT, 'site', 'content', 'runs.yaml'), encoding='utf-8'))
    site_build.check_search_folders(runs)


def test_unlisted_search_folder_is_rejected(tmp_path):
    # go-red: a search folder that no run claims must stop the build
    (tmp_path / 'listed-2026-01-01').mkdir()
    (tmp_path / 'README.md').write_text('not a folder')
    runs = [{'id': 'a', 'source': 'searches/listed-2026-01-01/numbers.md'}]
    site_build.check_search_folders(runs, str(tmp_path))
    (tmp_path / 'forgotten-2026-01-02').mkdir()
    with pytest.raises(site_build.SchemaError, match='forgotten-2026-01-02'):
        site_build.check_search_folders(runs, str(tmp_path))
    runs[0]['folders'] = ['searches/forgotten-2026-01-02/']
    site_build.check_search_folders(runs, str(tmp_path))


def _site_cfg():
    return site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'site.yaml'))


def test_toolkit_numbers_come_from_the_validation_file(built):
    import json
    cfg = _site_cfg()
    nums = json.load(open(os.path.join(ROOT, cfg['toolkit']['numbers'])))
    rec = nums['toi_recovery']
    limits = read('limits', 'index.html')
    assert f"{rec['found']} of {rec['total']}" in limits
    process = read('process', 'index.html')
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
    page = read('falsification', 'index.html')
    assert re.search(r'<a class="path" href="[^"]+/blob/main/calibration/vetting_gates_v1\.yaml">', page)


def test_every_search_is_on_the_searches_page(built):
    page = read('searches', 'index.html')
    runs = site_build.load_yaml(os.path.join(ROOT, 'site', 'content', 'runs.yaml'))
    for r in runs:
        assert f'href="../searches/{r["id"]}/"' in page
        detail = read('searches', r['id'], 'index.html')                 # each search has its own page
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
        site_build.repo_href({'repo': 'https://example.org/r'}, 'TIC278139343', 'data/no_such_file.json')



    for path in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True):
        if path.endswith('404.html'):
            continue
        html = open(path, encoding='utf-8').read()
        for href in re.findall(r'(?:href|src)="([^"#]+)(?:#[^"]*)?"', html):
            if re.match(r'https?:|mailto:|data:', href):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(path), href))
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
    toi = read('cases', 'tic-279475441', 'index.html')
    assert 'Origin: NASA candidate' in toi and 'exofop.ipac.caltech.edu' in toi and 'What the source says' in toi
    own = read('cases', 'tic-278139343', 'index.html')
    assert 'Origin: Found here' in own and 'Publication: Not submitted' in own
    assert 'Publication: Paper drafted' in read('cases', 'tic-38699429', 'index.html')
    cards = read('cases', 'index.html')
    assert 'data-origin="toi"' in cards and 'data-publication="drafted"' in cards


def test_images_have_alt_text(built):
    for path in glob.glob(os.path.join(site_build.OUT, '**', '*.html'), recursive=True):
        for img in re.findall(r'<img\b[^>]*>', open(path, encoding='utf-8').read()):
            assert re.search(r'alt="[^"]+"', img), f'{path}: {img}'


# ---- go-red: the schema check must be able to fail ----
def good_case():
    path = os.path.join(ROOT, 'cases', 'TIC278139343', 'case.yaml')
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

    def bad_publication(c):
        c['publication'] = {'state': 'famous'}

    def submitted_without_go_ahead(c):
        c['publication'] = {'state': 'submitted', 'where': 'A journal', 'date': '2026-12-01'}

    def published_without_link(c):
        c['publication'] = {'state': 'published', 'where': 'A journal', 'date': '2026-12-01', 'go_ahead': '2026-11-30'}

    def b_name(c):
        c['headline'] = 'TIC 278139343 b is a planet'

    def wrong_folder(c):
        c['id'] = 'TIC 1'

    def missing_figure(c):
        c['figures'] = [{'src': 'figures/nope.png', 'alt': 'x', 'caption': 'x'}]

    def no_alt(c):
        c['figures'][0].pop('alt')

    return [drop('verdict'), drop('tests'), drop('facts'), drop('status_line'), fact_without_source, unknown_test,
            bad_outcome, convicted_without_failure, b_name, wrong_folder, missing_figure, no_alt,
            bad_origin, outside_origin_without_source, source_without_link, source_without_claim,
            bad_publication, submitted_without_go_ahead, published_without_link,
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
    html = read('cases', 'tic-38699429', 'index.html')
    assert 'Unmeasured' in html


def test_matrix_marks_not_applicable_cells(built):
    """Star-pair tests on a planet candidate show "n/a"; tests that apply but were never run stay empty."""
    html = read('falsification', 'index.html')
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
