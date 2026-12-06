"""The CI shortcuts (tools/ci_scope.py) must never skip a test that a change could affect.

- website-only changes run the website tests;
- cases, reports, docs and search folders the slow tests don't read run everything but the slow tests;
- anything else (code, cutoffs, test data, the slow tests, a search folder they read) runs everything;
- a draft gets the quick tests at most, and the full suite once it is marked ready.
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import ci_scope  # noqa: E402

SLOW_IDS = {'TTS-0013', 'TTS-0053'}


def test_website_only_change_runs_website_tests():
    assert ci_scope.scope(['site/templates/base.html', 'site/static/style.css', 'tests/test_site.py']) == 'site'


@pytest.mark.parametrize('paths', [
    ['cases/TTC-0001/case.yaml'],
    ['cases/TTC-0001/REPORT.md', 'site/content/runs.yaml'],
    ['docs/PROCESS_GUIDE.md', 'README.md', 'AGENTS.md'],
    ['searches/TTS-0040/REPORT.md', 'searches/TTS-0040/data/peaks.csv'],
    ['reviews/2026-11-27-ffi-detection-recheck.md'],
    ['ops/hourly/LEDGER.md', 'ops/verdicts/runs/r1/part-0001.csv.gz'],   # the nightly backup
    ['tests/test_gates_go_red.py'],                         # a fast test: it still runs in "quick"
    ['searches/README.md', 'searches/TTS-0040/README.md'],  # a hunt's new row in the searches table
])
def test_results_change_skips_only_the_slow_tests(paths):
    assert ci_scope.scope(paths, slow_ids=SLOW_IDS) == 'quick'


@pytest.mark.parametrize('paths', [
    [],                                                     # nothing known: run everything
    ['site/templates/base.html', 'tools/gates.py'],         # one signal file is enough
    ['cases/TTC-0001/case.yaml', 'tools/transit/vet.py'],
    ['calibration/vetting_gates_v1.yaml'],
    ['tests/test_scorecard.py'],                            # the slow tests themselves
    ['tests/test_toolkit_search.py'],
    ['tests/conftest.py'],
    ['tests/scorecard_baseline.json'],                      # test data
    ['tests/expected_values.json'],
    ['searches/TTS-0053/data/long_tois.csv'],               # a search folder the scorecard reads
    ['searches/TTS-0013/data/x.json'],
    ['searches/eb-search-2026-11-24/REPORT.md'],            # not a numbered search folder
    ['requirements.lock'],
    ['.github/workflows/ci.yml'],
    ['tools/ci_scope.py'],
    ['site/../tools/gates.py'],
    ['cases/../tools/gates.py'],
    ['sitemap/tools.py'],
    ['setup.py'],                                           # an unknown top-level file
])
def test_anything_else_runs_the_full_suite(paths):
    assert ci_scope.scope(paths, slow_ids=SLOW_IDS) == 'full'


def test_draft_gets_quick_tests_until_ready():
    assert ci_scope.scope(['tools/gates.py'], slow_ids=SLOW_IDS, draft=True) == 'quick'
    assert ci_scope.scope(['site/static/style.css'], slow_ids=SLOW_IDS, draft=True) == 'site'
    assert ci_scope.scope([], slow_ids=SLOW_IDS, draft=True) == 'quick'


def test_go_red_a_search_folder_read_by_the_slow_tests_is_not_quick():
    """The real list, from the code: every search folder tools/scorecard.py names must force the full suite."""
    named = set(re.findall(r'TTS-\d{4}', open(os.path.join(ROOT, 'tools', 'scorecard.py')).read()))
    assert named, 'scorecard.py names no search folder: update this test'
    found = ci_scope.slow_inputs()
    assert named <= found
    for sid in named:
        assert ci_scope.scope([f'searches/{sid}/data/x.csv']) == 'full'


def test_slow_tests_exist_and_the_jobs_cover_every_test():
    for t in ci_scope.SLOW_TESTS:
        assert os.path.exists(os.path.join(ROOT, t)), t
    quick, full = ci_scope.pytest_args('quick'), ci_scope.pytest_args('full')
    assert all(f'--ignore={t}' in quick for t in ci_scope.SLOW_TESTS)
    # full = this job plus the scorecard job: only the scorecard is left out here
    assert full == f'tests --ignore={ci_scope.SCORECARD_TEST}'


def test_auto_merge_still_runs_when_the_scorecard_job_is_skipped():
    """28 Nov 2026: site and quick PRs passed but never merged, because a job without a status function is
    skipped when any job up its chain (here "scorecard") was skipped. Every job after "scope" must use one."""
    import yaml
    jobs = yaml.safe_load(open(os.path.join(ROOT, '.github', 'workflows', 'ci.yml')))['jobs']
    for name in ('tests', 'auto-merge'):
        cond = jobs[name]['if']
        assert '!cancelled()' in cond or 'always()' in cond, name
    assert "needs.tests.result == 'success'" in jobs['auto-merge']['if']


def test_go_red_nothing_slow_reads_the_searches_table():
    # searches/README.md is "quick" only because no slow test and nothing in tools/ reads it. If that changes,
    # take it out of ci_scope.QUICK_FILES.
    import pathlib
    root = pathlib.Path(ci_scope.ROOT)
    files = [root / p for p in ci_scope.SLOW_TESTS + ('tests/conftest.py',)] + list((root / 'tools').rglob('*.py'))
    hits = [str(f.relative_to(root)) for f in files if f.name != 'ci_scope.py'
            and 'searches/README' in f.read_text(encoding='utf-8')]
    assert hits == []


def test_hunt_queue_only_changes_get_the_queue_scope():
    # a claim PR or the nightly queue review touches only hunts/: check those files, skip DIPLO and the suite
    assert ci_scope.scope(['hunts/queue/Q-0042.md'], slow_ids=set()) == 'queue'
    assert ci_scope.scope(['hunts/claims/C-0008.md', 'hunts/REVIEW_LOG.md'], slow_ids=set()) == 'queue'
    # a results PR that also finishes its queue item is "quick", never "queue"
    assert ci_scope.scope(['hunts/queue/Q-0042.md', 'searches/TTS-0300/README.md'], slow_ids=set()) == 'quick'
    assert ci_scope.scope(['hunts/queue/Q-0042.md', 'tools/hunt_queue.py'], slow_ids=set()) == 'full'
    assert 'test_hunt_queue.py' in ci_scope.pytest_args('queue')
