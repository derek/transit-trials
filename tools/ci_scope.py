#!/usr/bin/env python3
"""Decide how much of the test suite a pull request needs.

Reads the changed file paths (one per line) on stdin and prints one word:

  queue   every changed file is under hunts/ (a claim, a finished item, the nightly queue review): check those files
          only (tests/test_hunt_queue.py and `hunt_queue.py check`), without installing DIPLO
  site    every changed file is website-only: run the website tests
  quick   nothing changed that the slow simulated-search tests read (SLOW_TESTS below): run every
          test except those (all known answers, go-red, frozen-cutoff and site tests still run)
  full    anything else, or nothing to go on: run everything

It fails towards "full". An empty list, a path it does not recognise, or any file under tools/,
calibration/, .github/ (except a hand-run workflow, see hand_run_workflow below), a requirements file, a test data file, one of the slow tests themselves or a
search folder named in tools/ or the slow tests means the whole suite runs. Case folders, reports,
docs, the nightly ops/ backup and the website cannot change how a signal is found or judged, so they get "quick".

A nightly run of the full suite on main (.github/workflows/ci.yml, schedule) catches anything this
rule wrongly treats as safe.

`--draft` caps the answer at "quick": a draft pull request gets the quick tests while it is being
worked on, and the full suite when it is marked ready for review (that event starts a new run).

`--pytest-args SCOPE` prints the pytest arguments for the second test job of that scope.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITE_ONLY = ('site/',)
SITE_FILES = ('tests/test_site.py',)

# The slow group: about 97% of the suite's run time (timed 28 Nov 2026). They simulate light curves and
# re-run the search on them, so they read only code, cutoffs, their own test files and a few search folders.
SCORECARD_TEST = 'tests/test_scorecard.py'
SLOW_TESTS = (SCORECARD_TEST, 'tests/test_toolkit_search.py', 'tests/test_toolkit_deep.py',
              'tests/test_toolkit_circumbinary.py')

# Folders and top-level files that the slow tests never read. Everything else counts as code.
QUICK_DIRS = ('cases/', 'docs/', 'ops/', 'reviews/', 'site/', 'hunts/')
QUEUE_ONLY = ('hunts/',)  # the hunt queue files (tools/hunt_queue.py): nothing in tools/ or the tests reads them for science  # ops/: the nightly backup of project files (tools/backup_state.py)
# searches/README.md is the table of searches that every hunt adds a row to; nothing in tools/ or the slow tests reads
# it (checked 6 Dec 2026), yet until then it alone sent 50 of 85 pull requests in two days to the full suite.
QUICK_FILES = ('README.md', 'AGENTS.md', 'CLAUDE.md', 'LICENSE', 'LICENSE-CC-BY-4.0.txt', 'CHANGELOG.md', '.zenodo.json',
               'tests/test_site.py', 'searches/README.md')
SEARCH_ID = re.compile(r'searches/(TTS-\d{4})/')


def slow_inputs(root=ROOT):
    """Search folders (TTS-NNNN) named anywhere in tools/ or the slow tests: their files can change a slow result."""
    files = [os.path.join(root, p) for p in SLOW_TESTS + ('tests/conftest.py',)]
    for d, _, names in os.walk(os.path.join(root, 'tools')):
        files += [os.path.join(d, n) for n in names if n.endswith('.py')]
    ids = set()
    for f in files:
        try:
            ids |= set(re.findall(r'TTS-\d{4}', open(f, encoding='utf-8').read()))
        except OSError:
            pass
    return ids


WORKFLOWS = '.github/workflows/'
CI_WORKFLOW = WORKFLOWS + 'ci.yml'
_ON_KEY = re.compile(r"""^(?:on|'on'|"on")\s*:\s*(.*)$""")
_KEY = re.compile(r'^([A-Za-z_]+)\s*:')


def workflow_triggers(text):
    """The events that start a workflow (the keys of its top-level `on:`), or None when they can't be read for
    certain. A small reader for the plain layouts only, so the scope job needs no YAML package; anything
    unusual (anchors, quoted events, a second `on:`) gives None, which means the full suite."""
    lines = [ln.rstrip() for ln in text.splitlines()]
    starts = [i for i, ln in enumerate(lines) if _ON_KEY.match(ln)]
    if len(starts) != 1:
        return None
    rest = _ON_KEY.match(lines[starts[0]]).group(1).split(' #')[0].strip()
    if rest:                                    # on: push   or   on: [push, workflow_dispatch]
        names = rest[1:-1].split(',') if rest.startswith('[') and rest.endswith(']') else [rest]
        names = [n.strip() for n in names]
        return set(names) if all(re.fullmatch(r'[a-z_]+', n) for n in names) else None
    events, indent = set(), None
    for ln in lines[starts[0] + 1:]:
        if not ln.strip() or ln.lstrip().startswith('#'):
            continue
        depth = len(ln) - len(ln.lstrip())
        if depth == 0:
            break                               # the next top-level key: the `on:` block is over
        if '\t' in ln[:depth]:
            return None
        indent = depth if indent is None else indent
        if depth < indent:
            return None
        if depth == indent:
            m = _KEY.match(ln.strip())
            if not m:
                return None
            events.add(m.group(1))
    return events or None


def hand_run_workflow(p, root=ROOT):
    """True for a workflow file that only a person (or a script) can start: its one trigger is
    `workflow_dispatch`, and ci.yml does not name it. Such a file (a one-off grading or research run) is never run
    by a push or a pull request and no check depends on it, so the slow tests cannot be changed by it; the quick
    tests still check that it is valid YAML (tests/test_workflows_parse.py). ci.yml itself, any workflow ci.yml
    starts or names, anything started by push, pull_request, schedule, workflow_run or workflow_call, a deleted
    file and a file that can't be read all keep the full suite."""
    name = p[len(WORKFLOWS):]
    if not p.startswith(WORKFLOWS) or '/' in name or not name.endswith(('.yml', '.yaml')) or p == CI_WORKFLOW:
        return False
    try:
        text = open(os.path.join(root, p), encoding='utf-8').read()
        ci = open(os.path.join(root, CI_WORKFLOW), encoding='utf-8').read()
    except (OSError, UnicodeDecodeError):
        return False
    if name in ci:
        return False
    return workflow_triggers(text) == {'workflow_dispatch'}


def _quick_ok(p, slow_ids, root=ROOT):
    if p.startswith(QUICK_DIRS) or p in QUICK_FILES:
        return True
    if p.startswith(WORKFLOWS):
        return hand_run_workflow(p, root)
    if p.startswith('tests/'):
        # another fast test file: it still runs in "quick"; data files and the slow tests do not qualify
        return p.endswith('.py') and '/' not in p[len('tests/'):] and p not in SLOW_TESTS + ('tests/conftest.py',)
    m = SEARCH_ID.match(p)
    return bool(m) and m.group(1) not in slow_ids


def scope(paths, slow_ids=None, draft=False, root=ROOT):
    sc = _scope(paths, slow_ids, root)
    return 'quick' if draft and sc == 'full' else sc


def _scope(paths, slow_ids=None, root=ROOT):
    paths = [p.strip() for p in paths if p.strip()]
    if not paths:
        return 'full'
    for p in paths:
        if p.startswith('/') or '..' in p.split('/'):
            return 'full'
    if all(p.startswith(QUEUE_ONLY) for p in paths):
        return 'queue'
    if all(p.startswith(SITE_ONLY) or p in SITE_FILES for p in paths):
        return 'site'
    slow_ids = slow_inputs() if slow_ids is None else slow_ids
    if all(_quick_ok(p, slow_ids, root) for p in paths):
        return 'quick'
    return 'full'


def pytest_args(sc):
    """Arguments for the main test job. In "full" the scorecard runs in a job of its own, side by side."""
    if sc == 'queue':
        return 'tests/test_hunt_queue.py tests/test_ci_scope.py'
    if sc == 'site':
        return 'tests/test_site.py tests/test_ci_scope.py'
    if sc == 'quick':
        return 'tests ' + ' '.join(f'--ignore={t}' for t in SLOW_TESTS)
    return f'tests --ignore={SCORECARD_TEST}'


if __name__ == '__main__':
    if sys.argv[1:2] == ['--pytest-args']:
        print(pytest_args(sys.argv[2]))
    else:
        print(scope(sys.stdin.read().splitlines(), draft='--draft' in sys.argv[1:]))
