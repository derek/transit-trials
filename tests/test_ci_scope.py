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


def test_auto_merge_reads_draft_state_live_and_never_merges_a_part_tested_draft_run():
    """7 Dec 2026 (PR 630): a push and "ready for review" in the same second cancelled the ready run; the
    surviving run's event still said draft, so a green pull request was never merged. The job now asks GitHub
    for the state as it is, and a run that began as a draft merges only if it ran every test a ready pull
    request needs."""
    import yaml
    jobs = yaml.safe_load(open(os.path.join(ROOT, '.github', 'workflows', 'ci.yml')))['jobs']
    job = jobs['auto-merge']
    assert 'pull_request.draft' not in job['if']
    assert 'scope' in job['needs'] and 'tests' in job['needs']
    first = job['steps'][0]
    assert 'if' not in first                      # runs for pull requests and for the pin-bump start alike
    for needed in ('.draft', '"$draft" = false', '"$held" = false', '"$sha" = "$HEAD_SHA"',
                   '"$RAN_SCOPE" = "$READY_SCOPE"', 'SKIP=true'):
        assert needed in first['run'], needed
    for step in job['steps'][1:]:
        assert "env.SKIP != 'true'" in step['if'], step['name']
    scope_run = [s for s in jobs['scope']['steps'] if s.get('id') == 'scope'][0]['run']
    assert 'ready_scope=$(git diff --name-only HEAD^1 HEAD | python3 tools/ci_scope.py)' in scope_run
    assert 'ready_scope' in jobs['scope']['outputs']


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


# --- workflow files (7 Dec 2026) ---------------------------------------------------------------------------------
# TT PR 598 added one hand-run grading workflow next to results files and got the full suite plus the scorecard
# (about 20 minutes) for it. A workflow that only `workflow_dispatch` starts, and that ci.yml does not name, is
# "quick"; every other workflow file still runs everything.

CI_YML = "name: CI\non:\n  pull_request:\n  push:\njobs:\n  a:\n    steps:\n      - run: gh workflow run site.yml\n"
HAND_RUN = ("# a grading run\nname: Blind C\n\non:\n  workflow_dispatch:\n    inputs:\n      diplo:\n"
            "        required: true\n\npermissions:\n  contents: read\njobs:\n  a:\n    steps: []\n")


def _repo(tmp_path, **files):
    wf = tmp_path / '.github' / 'workflows'
    wf.mkdir(parents=True)
    (wf / 'ci.yml').write_text(CI_YML)
    for name, text in files.items():
        (wf / name.replace('_yml', '.yml')).write_text(text)
    return str(tmp_path)


def test_new_hand_run_workflow_with_results_files_is_quick(tmp_path):
    root = _repo(tmp_path, blind_yml=HAND_RUN)
    paths = ['.github/workflows/blind.yml', 'searches/TTS-0300/README.md', 'docs/PROCESS_GUIDE.md']
    assert ci_scope.scope(paths, slow_ids=SLOW_IDS, root=root) == 'quick'
    assert ci_scope.scope(['.github/workflows/blind.yml'], slow_ids=SLOW_IDS, root=root) == 'quick'
    # one code file next to it is still enough for the full suite
    assert ci_scope.scope(paths + ['tools/gates.py'], slow_ids=SLOW_IDS, root=root) == 'full'


@pytest.mark.parametrize('text', [
    HAND_RUN.replace('  workflow_dispatch:\n', '  workflow_dispatch:\n  push:\n    branches: [main]\n', 1),
    HAND_RUN.replace('on:\n  workflow_dispatch:', 'on:\n  pull_request:\n  workflow_dispatch:'),
    HAND_RUN.replace('on:\n  workflow_dispatch:', 'on:\n  schedule:\n    - cron: "1 2 * * *"\n  workflow_dispatch:'),
    HAND_RUN + 'on:\n  push:\n',                                     # a second on: block
    'on: [push, workflow_dispatch]\njobs: {}\n',
    'on: push\njobs: {}\n',
    'on:\n  workflow_run:\n    workflows: [CI]\njobs: {}\n',
    'on:\n  workflow_call:\njobs: {}\n',
    'on: {workflow_dispatch: {}, push: {}}\njobs: {}\n',             # a layout the reader does not know
    'on: &x\n  workflow_dispatch:\njobs: {}\n',
    'jobs: {}\n',                                                   # no trigger to read
    '',
])
def test_go_red_a_workflow_that_anything_else_can_start_runs_the_full_suite(tmp_path, text):
    root = _repo(tmp_path, other_yml=text)
    assert ci_scope.scope(['.github/workflows/other.yml', 'docs/x.md'], slow_ids=SLOW_IDS, root=root) == 'full'


def test_go_red_ci_itself_what_ci_names_and_missing_files_run_the_full_suite(tmp_path):
    root = _repo(tmp_path, site_yml=HAND_RUN, blind_yml=HAND_RUN)
    full = lambda p: ci_scope.scope([p], slow_ids=SLOW_IDS, root=root) == 'full'  # noqa: E731
    assert full('.github/workflows/ci.yml')
    assert full('.github/workflows/site.yml')          # hand-run, but ci.yml starts it
    assert full('.github/workflows/deleted.yml')       # removed by the pull request: not on disk
    assert full('.github/workflows/sub/blind.yml')
    assert full('.github/workflows/blind.txt')
    assert full('.github/scripts/helper.py')           # anything else under .github/
    assert full('.github/dependabot.yml')
    assert not full('.github/workflows/blind.yml')


def test_trigger_reader_agrees_with_yaml_on_every_real_workflow():
    """The small reader must give the same events as a real YAML parser for each workflow in this repository,
    and the checks' own workflow must never count as hand-run."""
    import pathlib
    yaml = pytest.importorskip('yaml')
    files = sorted((pathlib.Path(ROOT) / '.github' / 'workflows').glob('*.y*ml'))
    assert files
    for f in files:
        doc = yaml.safe_load(f.read_text())
        on = doc.get('on', doc.get(True))               # PyYAML reads a bare `on` as True
        want = {on} if isinstance(on, str) else set(on)
        assert ci_scope.workflow_triggers(f.read_text()) == want, f.name
        rel = f'.github/workflows/{f.name}'
        assert ci_scope.hand_run_workflow(rel) == (want == {'workflow_dispatch'} and f.name not in
                                                   (pathlib.Path(ROOT) / ci_scope.CI_WORKFLOW).read_text()), f.name
    for name in ('ci.yml', 'site.yml', 'release.yml', 'modal-deploy.yml', 'diplo-pin-bump.yml'):
        assert ci_scope.scope([f'.github/workflows/{name}'], slow_ids=SLOW_IDS) == 'full', name
