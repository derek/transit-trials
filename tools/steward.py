#!/usr/bin/env python3
"""The steward: what DIPLO's science line needs next, checked once an hour (docs/STEWARD.md).

It lives here, not in DIPLO, because it is about how this project runs its work; DIPLO stays a tool (Derek, 6 Dec
2026). It only reads DIPLO's ROADMAP.md and docs/ideas/ files from a checkout of derek/diplo.

In plain words: releasing is automatic, but nothing used to start the next science item or notice a stuck pull
request until someone happened to look. An hourly scheduled task in the Transit Trials project runs this script
first. When it prints `STEWARD: quiet` the run stops at once (that is most hours, so most runs cost very little).
Otherwise it lists what to do, and the run does it:

- **START**: fewer than LIMIT science items are still being built, so the top Next item that is not in flight yet
  should get its own science thread ("{Codename}: ..."). The run asks the project coordinator to open it. An item
  whose pull request is marked ready is built and only waiting its turn to ship (one science change per release):
  it stays in flight, so it is never started twice, but it no longer takes one of the LIMIT slots (Derek, 7 Dec
  2026). `start-message` prints the exact message for the coordinator; `--rehearse` shows what a free slot would
  start without recording anything.
- **NUDGE**: a pull request is stuck: green but unmerged for more than 3 hours, a failed check, a release pull
  request open for more than 6 hours, a science draft with no push for 12 hours (any other draft: 2 days). (Workflow-file changes merge themselves since
  7 Dec 2026, with the AUTOMERGE_TOKEN secret, so they are treated like any other pull request.)
- **Stuck checks** (a NUDGE too): a ready pull request whose head commit has a workflow run queued for more than 45
  minutes with no jobs, or a run that failed at startup (`startup_failure`). Nothing else notices these: no check ever
  appears, so the pull request just sits (diplo #150, 7 Dec 2026). The nudge suggests a re-run or an empty merge of main.
- **BOOKKEEPING**: an idea shipped (its code name is in a GitHub release title) but its file still says otherwise.
- **STALLED START**: the steward asked for a science thread more than 12 hours ago and no pull request has
  appeared. The item keeps its slot (up to 7 days) so nothing is started on top of a dead thread.
- **PROMOTE**: fewer than NEXT_MIN science items are on the Next list, so the strongest waiting idea should move
  up: most hunt evidence (seen counts of the findings it answers), then the order of ROADMAP.md's "Waiting just
  behind these" line. Ideas whose `needs:` are not released yet, conditional ideas and shelved ones are skipped.
- **FINDINGS**: a hunt finding whose answering ideas have all shipped, at least one switched on (not `default: off`), is closed (`status: done`, `fixed_in:`,
  `fixed_at_count:`); a closed finding seen again after that is reopened (`reopened: <version>`), because the fix did
  not hold, and then counts as needing a new idea. `findings --apply` edits the files.
- **REVISIT**: a finding linked to a shelved idea was seen again since the last report, so the shelved idea may be
  worth a redesign (the coordinator decides; nothing is started).
- **NEW IDEA**: a Transit Trials hunt finding (hunts/findings/F-NNNN.md) has been seen in two or more searches and no
  idea file covers it yet (`findings:` in an idea file, or the finding's own `fix:`). `draft-idea` writes the file.

The script never merges, closes or edits a pull request, and never starts anything itself. It reads GitHub with
`gh api` (REST), so it works in any Claude session and on any computer with the GitHub CLI. Pure functions below
the loaders are tested offline in tests/test_steward.py.

    python3 tools/steward.py report --diplo ../diplo [--state FILE] [--update-state] [--json]
    python3 tools/steward.py report --diplo ../diplo --rehearse     # as if a slot were free; records nothing
    python3 tools/steward.py start-message docs/ideas/<file>.md --diplo ../diplo [--in-use N]
    python3 tools/steward.py draft-idea F-NNNN --diplo ../diplo     # writes <diplo>/docs/ideas/<slug>.md
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LIMIT = 3                     # science items being built at once (Derek's token cut, 6 Dec 2026: two or three);
                              # built items waiting to ship do not count (Derek, 7 Dec 2026)
GREEN_STALL_H = 3             # a green, ready pull request should have merged within this
RELEASE_RED_H = 0.5             # a release pull request's required check red this long is named (8 Dec 2026, diplo 0.17.0)
RELEASE_STALL_H = 6           # a release pull request runs Trackway and the scorecard; longer than this is stuck
DRAFT_IDLE_H = 12             # a science draft with no push for this long has stalled (was 48 until 7 Dec 2026:
                              # at several releases a day, two days is far too long to notice)
DRAFT_IDLE_OTHER_H = 48       # ... any other DIPLO draft (docs, ci, a parked note): the old two days
QUEUED_STALL_MIN = 45         # a workflow run queued this long with no jobs never started (7 Dec 2026: diplo #150)
STALE_REPORT_H = 3            # the steward's own last good report is older than this: runs were missed
REVIEW_EVERY_H = 24           # the open-ended "does anything look wrong?" pass, once a day or when a self-check fires
NO_CHECKS_MIN = 45            # a ready release pull request with no check at all this long after its last push
RENUDGE_H = 12                # the same nudge again only after this long
RENUDGE_DEREK_H = 24          # ... and a nudge only Derek can act on, once a day
STARTED_KEEP_H = 7 * 24       # a started item counts as in flight this long, until its pull request opens
STARTED_STALL_H = 12          # ... and after this long with no pull request, the coordinator hears about it
NEXT_MIN = 5                  # keep at least this many science items on the Next list
SKIP_GATES = {'environment', 'helper script', 'search script', 'site', 'ledger'}   # Transit Trials' own tooling
REPOS = ('derek/diplo', 'derek/transit-trials')
IN_FLIGHT_STATUS = {'next', 'now', 'idea'}


# ------------------------------------------------------------------ DIPLO's idea files and roadmap table (read only)
# The same simple format DIPLO's scripts/ideas.py reads (derek/diplo docs/ideas/README.md): `key: value` front matter,
# and the Now / Next rows of ROADMAP.md's "At a glance" table.

class ideas_mod:  # noqa: N801  (a small namespace, so the code below reads like DIPLO's own)
    IDEAS_DIR = 'docs/ideas'
    FRONT = re.compile(r'\A---\n(.*?)\n---\n', re.S)

    @staticmethod
    def parse(text, path=''):
        m = ideas_mod.FRONT.match(text)
        meta, body = {}, text
        if m:
            body = text[m.end():]
            for line in m.group(1).splitlines():
                if ':' in line and not line.startswith((' ', '#')):
                    k, v = line.split(':', 1)
                    meta[k.strip()] = re.sub(r'\s+#.*$', '', v.strip())
        idea = dict(meta, path=path, body=body.strip())
        idea.setdefault('status', 'idea')
        idea.setdefault('kind', 'science')
        pr = str(idea.get('pr', '')).lstrip('#')
        idea['pr'] = int(pr) if pr.isdigit() else None
        return idea

    @staticmethod
    def load(root):
        d = os.path.join(root, ideas_mod.IDEAS_DIR)
        out = {}
        for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if name.endswith('.md') and name != 'README.md':
                p = f'{ideas_mod.IDEAS_DIR}/{name}'
                with open(os.path.join(d, name)) as f:
                    out[p] = ideas_mod.parse(f.read(), p)
        return out

    @staticmethod
    def glance(roadmap):
        rows = []
        for line in roadmap.splitlines():
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if line.startswith('|') and len(cells) >= 3 and cells[0] in ('Now', 'Next'):
                m = re.search(r'\]\(([^)]+)\)', cells[1])
                rows.append((cells[0], cells[1], cells[2], os.path.normpath(m.group(1)) if m else None))
        return rows

    @staticmethod
    def plain_title(cell):
        return re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', cell).strip()


def now_utc():
    return dt.datetime.now(dt.timezone.utc)


def parse_time(s):
    return dt.datetime.fromisoformat(str(s).replace('Z', '+00:00')) if s else None


def hours_since(s, now):
    t = parse_time(s)
    return (now - t).total_seconds() / 3600 if t else None


# ------------------------------------------------------------------ what is shipped, what is in flight

def shipped_names(release_titles):
    """'DIPLO 0.11.0 "Clearing"' -> {'Clearing': '0.11.0'}."""
    out = {}
    for t in release_titles:
        m = re.match(r'DIPLO (\d+\.\d+\.\d+)\s+"([A-Za-z]+)"', t or '')
        if m:
            out.setdefault(m.group(2), m.group(1))
    return out


def bookkeeping(ideas, shipped):
    """Ideas whose code name is in a release title but whose file is not marked released: [(path, name, version)]."""
    out = []
    for p, i in sorted(ideas.items()):
        n = i.get('code_name')
        if n and n in shipped and i['status'] != 'released':
            out.append((p, n, shipped[n]))
    return out


def is_release_pr(pr):
    return (pr.get('head') or {}).get('ref', '').startswith('release-please') or \
        str(pr.get('title', '')).startswith('chore(main): release')


CODE_PATHS = ('tools/', 'calibration/', 'scripts/', 'tests/', 'benchmarks/', 'pyproject.toml')


HOUSEKEEPING = ('chore', 'docs', 'ci', 'test', 'deps', 'queue', 'claim')


def housekeeping(pr):
    """A chore, docs, ci, test or deps pull request (by its conventional-commit title) never builds a science item,
    even when it edits idea files, scripts and tests (diplo PR 157, 6 Dec 2026). Science pull requests are feat: or fix:."""
    return bool(re.match(r'^(%s)(\(.*?\))?!?:' % '|'.join(HOUSEKEEPING), str(pr.get('title', '')).strip(), re.I))


def parked(pr):
    """A draft with the `hold` label is parked on purpose (Derek, 9 Dec 2026: Calendar #245, Kepler reader #237): it
    is not being built right now, so it takes no science slot."""
    return bool(pr.get('draft')) and 'hold' in {lb['name'] for lb in pr.get('labels', [])}


def builds_something(files):
    """Does a pull request change code, cutoffs or tests? (A docs-only pull request that edits idea files, such as
    roadmap bookkeeping, a rule in AGENTS.md or a new idea, is not building one.)"""
    return any(f.startswith(CODE_PATHS) for f in files)


def in_flight(ideas, open_prs, pr_files, started, shipped, now):
    """The science ideas being built now: {path: why}. An idea is in flight when it is a science idea that has not
    shipped and (a) its file says status now, (b) its `pr:` is an open pull request, (c) an open, non-release pull
    request in derek/diplo edits its file and changes more than docs (or adds a new idea file and names no existing
    one), or (d) the steward started it less than STARTED_KEEP_H hours ago."""
    open_nums = {pr['number'] for pr in open_prs if not parked(pr)}
    out = {}

    def science(p):
        i = ideas.get(p)
        return i is not None and i['kind'] == 'science' and i['status'] in IN_FLIGHT_STATUS \
            and not (i.get('code_name') and i['code_name'] in shipped)

    for p, i in ideas.items():
        if not science(p):
            continue
        if i['status'] == 'now':
            out[p] = 'on the Now list'
        elif i.get('pr') in open_nums:
            out[p] = f"pull request #{i['pr']} is open"
    for pr in open_prs:
        files = pr_files.get(pr['number'], ())
        if is_release_pr(pr) or housekeeping(pr) or parked(pr) or not builds_something(files):
            continue
        mine = [f for f in files if f.startswith(ideas_mod.IDEAS_DIR + '/') and science(f)]
        for f in mine:
            if f not in out:
                out[f] = f"pull request #{pr['number']} edits it"
        # A science pull request whose idea file is not on main yet (the thread wrote the idea itself) is being built
        # all the same: count it once, by the first idea file it adds (Silhouette, diplo #171, 7 Dec 2026).
        new = sorted(f for f in files if f.startswith(ideas_mod.IDEAS_DIR + '/') and f.endswith('.md')
                     and not f.endswith('README.md') and f not in ideas)
        if not mine and new and new[0] not in out:
            out[new[0]] = f"pull request #{pr['number']} adds it"
    for p, when in (started or {}).items():
        h = hours_since(when, now)
        if science(p) and p not in out and h is not None and h < STARTED_KEEP_H:
            out[p] = f'started by the steward {h:.0f} h ago'
    return out


def waiting_to_ship(ideas, open_prs, pr_files, flight):
    """The in-flight ideas that are built and only waiting their turn to ship: {path: pull request number}. That is
    an idea whose pull request (its `pr:`, or the open pull request that edits its file and changes code) is marked
    ready, not a draft: a science thread marks it ready only when it is built and graded (docs/STEWARD.md), and then
    it waits behind the releases ahead of it. It costs nothing while it waits, so it does not take a slot."""
    by_num = {pr['number']: pr for pr in open_prs}
    out = {}
    for p in flight:
        num = (ideas.get(p) or {}).get('pr')
        if num not in by_num:
            num = next((pr['number'] for pr in open_prs
                        if p in pr_files.get(pr['number'], ()) and not is_release_pr(pr) and not housekeeping(pr)
                        and builds_something(pr_files.get(pr['number'], ()))), None)
        if num in by_num and not by_num[num].get('draft'):
            out[p] = num
    return out


def stalled_starts(ideas, flight, started, now):
    """Items the steward started more than STARTED_STALL_H hours ago that are in flight only because of that
    (no Now status, no open pull request): [(path, hours)]."""
    out = []
    for p, when in sorted((started or {}).items()):
        h = hours_since(when, now)
        if h is not None and STARTED_STALL_H <= h < STARTED_KEEP_H and flight.get(p, '').startswith('started by'):
            out.append((p, h))
    return out


def released(ideas, slug_or_path):
    path = slug_or_path if slug_or_path.startswith(ideas_mod.IDEAS_DIR) else \
        f'{ideas_mod.IDEAS_DIR}/{slug_or_path.strip()}.md'
    i = ideas.get(path)
    return i is not None and i['status'] == 'released'


def evidence(idea, counts):
    return sum(counts.get(f, 0) for f in re.findall(r'F-\d{4}', str(idea.get('findings', ''))))


def waiting_order(roadmap):
    """Idea paths linked on ROADMAP.md's "Waiting just behind these" line(s), in order."""
    m = re.search(r'Waiting just behind these.*?(?:\n\n|\Z)', roadmap, re.S)
    return [os.path.normpath(x) for x in re.findall(r'\]\((docs/ideas/[^)]+)\)', m.group(0))] if m else []


def to_promote(roadmap, ideas, counts, shipped, n_min=NEXT_MIN):
    """When the Next list holds fewer than n_min science items: the ideas to move up, strongest first."""
    nxt = [path for stage, _, _, path in ideas_mod.glance(roadmap) if stage == 'Next' and path in ideas
           and ideas[path]['kind'] == 'science' and ideas[path]['status'] not in ('released', 'shelved', 'done')
           and not (ideas[path].get('code_name') in shipped)]
    room = n_min - len(nxt)
    if room <= 0:
        return []
    on_table = {path for _, _, _, path in ideas_mod.glance(roadmap)}
    wait = waiting_order(roadmap)
    pool = []
    for p, i in ideas.items():
        if p in on_table or i['kind'] != 'science' or i['status'] != 'idea' or i.get('conditional'):
            continue
        needs = [x for x in str(i.get('needs', '')).split(',') if x.strip()]
        if any(not released(ideas, x) for x in needs):
            continue
        ev = evidence(i, counts)
        rank = wait.index(p) if p in wait else len(wait)
        if ev == 0 and p not in wait:
            continue          # nothing says it matters yet: the coordinator picks those by hand
        pool.append((-ev, rank, p))
    return [(p, -ev) for ev, _, p in sorted(pool)[:room]]


def default_off_names(diplo):
    """Code names that a shipped config says it ships switched off: the `default: off` line of each config under
    tools/transit/configs/ names its change in its own comment ("Peel ships switched off"). Offline, files only."""
    d = os.path.join(diplo, 'tools', 'transit', 'configs')
    out = set()
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not name.endswith('.yaml'):
            continue
        with open(os.path.join(d, name)) as f:
            for line in f:
                if re.match(r'default:\s*off\b', line):
                    out |= set(re.findall(r'\b[A-Z][a-z]+\b', line.split('#', 1)[-1]))
    return out


def mark_default_off(ideas, diplo):
    """Set `ships_off` on every released idea whose code name is on a `default: off` config and that no `switched_on:`
    line says was switched on later (the exam ladder, derek/diplo docs/RELEASING.md). Returns `ideas`."""
    off = default_off_names(diplo)
    for i in ideas.values():
        i['ships_off'] = bool(i.get('status') == 'released' and i.get('code_name') in off and not i.get('switched_on'))
    return ideas


def load_ideas(diplo):
    return mark_default_off(ideas_mod.load(diplo), diplo)


def _on_version(i):
    return str(i.get('switched_on') or i.get('released_as'))


def finding_changes(findings, ideas):
    """[(finding id, 'close' | 'reopen' | 'reopen-off', version, count)] for hunt findings whose fix shipped switched
    on, did not hold, or only ever shipped switched off. A finding closes only when every idea answering it has
    shipped and at least one of them is switched on (`ships_off` unset): a change that ships `default: off` fixes
    nothing for a hunter (Derek, 10 Dec 2026; F-0012 and Peel)."""
    links = {}
    for p, i in ideas.items():
        for f in re.findall(r'F-\d{4}', str(i.get('findings', ''))):
            links.setdefault(f, []).append(i)
    out = []
    for f in findings:
        fid, n = f.get('id'), int(f.get('seen_count') or 0)
        linked = links.get(fid, [])
        if f.get('status') == 'done' and f.get('fixed_in') and f.get('fixed_at_count') not in (None, '', []):
            if n > int(f['fixed_at_count']):
                out.append((fid, 'reopen', str(f['fixed_in']), n))
            elif linked and all(i.get('ships_off') for i in linked):
                out.append((fid, 'reopen-off', str(f['fixed_in']), n))
            continue
        if f.get('status') not in ('open', 'fixing') or not linked:
            continue
        if all(i['status'] == 'released' and i.get('released_as') for i in linked) \
                and any(not i.get('ships_off') for i in linked):
            version = max((_on_version(i) for i in linked if not i.get('ships_off')),
                          key=lambda v: [int(x) for x in v.split('.')])
            if str(f.get('reopened', '')) != version:
                out.append((fid, 'close', version, n))
    return out


def apply_finding_changes(changes, tt=ROOT, today=None):
    """Edit hunts/findings files for finding_changes() (keeps the hunt_queue file format)."""
    sys.path.insert(0, os.path.join(tt, 'tools'))
    import hunt_queue as hq
    root = os.path.join(tt, 'hunts')
    today = today or now_utc().strftime('%Y-%m-%d')
    for fid, what, version, n in changes:
        it = hq.get(fid, root)
        if what == 'close':
            it['status'], it['fixed_in'], it['fixed_at_count'] = 'done', version, n
            it['fix'] = f'DIPLO {version}'
            note = f'- ({today}, steward) Closed: the DIPLO idea that answers this shipped in {version}. A hunt that sees it again adds itself with `hunt_queue.py seen`, which reopens it.'
        elif what == 'reopen-off':
            it['status'], it['reopened'] = 'open', f'{version} off'
            it.pop('fixed_at_count', None)
            note = f'- ({today}, steward) Reopened: the idea that answers this shipped in {version} switched off (`default: off`), so nothing is fixed yet. It closes when an answering idea ships switched on.'
        else:
            it['status'], it['reopened'] = 'open', version
            it.pop('fixed_at_count', None)
            note = f'- ({today}, steward) Reopened: seen again ({n} searches) after the fix shipped in {version}, so the fix did not hold.'
        it['_body'] = it['_body'].rstrip('\n') + '\n' + note + '\n'
        hq.save(it)
    return len(changes)


def to_start(roadmap, ideas, flight, limit=LIMIT, waiting=(), parked_ideas=()):
    """The Next items to start now, in roadmap order: as many as there are free slots. Items in `waiting` (built,
    waiting to ship) are in flight, so they are never picked, but they do not use a slot."""
    free = limit - len([p for p in flight if p not in waiting])
    if free <= 0:
        return []
    picks = []
    for stage, what, state, path in ideas_mod.glance(roadmap):
        if stage != 'Next' or not path or path in flight or path in parked_ideas:
            continue
        i = ideas.get(path)
        if not i or i['kind'] != 'science' or i['status'] in ('released', 'shelved', 'done', 'watch'):
            continue
        picks.append((path, ideas_mod.plain_title(what), i.get('code_name')))
        if len(picks) == free:
            break
    return picks


START_BRIEF = """\
Brief for the new thread:
- Read AGENTS.md in DIPLO and in Transit Trials, the idea file, docs/ideas/README.md and docs/RELEASE_NAMES.md. If
  the idea has no `code_name:`, pick one by those rules (one plain word, never a case name).
- Before building, check the evidence recurs (fix what recurs; nothing tuned to one star), and write the success bar
  into the idea file BEFORE any grading. Grade on a sealed blind set with pre-declared bars (Transit Trials
  docs/BLIND_TESTS.md and the fresh blind sets), never on Trackway's or a fresh scorecard's stars.
- Switch it on only through a new frozen cutoff file and a new shipped config version. Open the pull request as a
  draft, set `pr:` and `status: now` in the idea file, and add the `## Problem`, `## Why it mattered` and `## Fix`
  sections. Mark it ready only when built and graded: that frees its slot, the review and the deep scorecard run,
  and the bot ships it if nothing is worse. One science change per release: it waits in the queue behind the one
  before.
- Never poll long runs: wait for pull request notifications. Never hand-merge a diplo pull request while a release
  check is in flight. Give times in Pacific time."""


def start_message(path, title, code_name, in_use, limit=LIMIT):
    """The message the run sends the coordinator for one START line, word for word (docs/STEWARD.md step 4)."""
    name = code_name or '<Codename>'
    pick = '' if code_name else ' (it has no code name yet: the thread picks one)'
    return (f'A science slot is free ({in_use} of {limit} in use). Please start a thread titled '
            f'"{name}: {title}" for `{path}`{pick}.\n\n{START_BRIEF}')


# ------------------------------------------------------------------ stuck pull requests

def checks_state(runs):
    """check-runs of a commit -> 'failure' | 'pending' | 'success' | 'none'."""
    if not runs:
        return 'none'
    bad = {'failure', 'timed_out', 'action_required', 'startup_failure'}
    if any(r.get('conclusion') in bad for r in runs):
        return 'failure'
    if any(r.get('status') != 'completed' for r in runs):
        return 'pending'
    return 'success'


def run_problem(runs, now):
    """workflow runs of a pull request's head commit -> why the checks never ran, or None. A run that failed at
    startup (`startup_failure`) never made any check; a run still queued after QUEUED_STALL_MIN minutes with no jobs
    is stuck in the queue, so the required checks never start and nothing else says so (diplo #150, 7 Dec 2026).
    `runs` are items of `actions/runs?head_sha=` (with `jobs` counted by the loader as `job_count`, or None)."""
    for r in runs or []:
        if r.get('conclusion') == 'startup_failure':
            return f"workflow \"{r.get('name', 'run')}\" failed at startup (startup_failure)"
    for r in runs or []:
        if r.get('status') in ('queued', 'waiting', 'pending') and not r.get('job_count'):
            m = (hours_since(r.get('created_at'), now) or 0) * 60
            if m > QUEUED_STALL_MIN:
                return f"workflow \"{r.get('name', 'run')}\" stuck in the queue for {m:.0f} min with no jobs"
    return None


BILLING_NOTE = ('if the run log says billing or spending limit, that is not a test failure: do not re-run or push '
                'again, tell Derek once (AGENTS.md)')


HELD_SECTIONS = {'documentation', 'miscellaneous chores', 'tests', 'continuous integration', 'build system',
                 'styles', 'code refactoring'}


def held_release(pr):
    """A release pull request that lists only docs/ci/chore/test changes (8 Dec 2026, derek/diplo 0.17.1): the release
    bot holds it on purpose ("it waits for a real one"), starting no checks, so it is not stuck."""
    if not is_release_pr(pr):
        return False
    heads = {h.strip().lower() for h in re.findall(r'^###\s+(.+)$', pr.get('body') or '', re.M)}
    return bool(heads) and heads <= HELD_SECTIONS


def stuck(repo, pr, files, checks, now, runs_problem=None, red=None):
    """Why this open pull request needs a nudge, or None."""
    labels = {lb['name'] for lb in pr.get('labels', [])}
    if 'hold' in labels:
        return None
    idle = hours_since(pr.get('updated_at'), now) or 0
    age = hours_since(pr.get('created_at'), now) or 0
    if runs_problem and pr.get('draft'):        # a draft's checks must start too (a release draft sits in the queue)
        return f'{runs_problem}; suggested fix: re-run it, or merge main into the branch; {BILLING_NOTE}'
    if pr.get('draft'):
        science = not housekeeping(pr) and not is_release_pr(pr) and builds_something(files)
        if repo == 'derek/diplo' and idle > (DRAFT_IDLE_H if science else DRAFT_IDLE_OTHER_H):
            return f'draft with no activity for {idle:.0f} h'
        return None
    if runs_problem:
        return f'{runs_problem}; suggested fix: re-run it, or merge main into the branch; {BILLING_NOTE}'
    if held_release(pr):
        return None
    if is_release_pr(pr) and checks == 'none' and idle * 60 > NO_CHECKS_MIN:
        return f'release pull request: no check has started {idle * 60:.0f} min after its last update'
    if is_release_pr(pr) and red:
        names = ', '.join(f"{n} (red {h * 60:.0f} min)" for n, h in sorted(red.items()) if h >= RELEASE_RED_H)
        if names:
            return (f'release pull request blocked by a red required check: {names}. Find the pull request that fixes '
                    'it (derek/diplo also opens a `release-blocked` issue after 30 min, 9 Dec 2026): DIPLO merges a fix to check scripts, tests, workflows or docs during the freeze by itself '
                    '(docs/RELEASING.md); a fix under tools/ needs the `release-fix` label')
    if checks == 'failure':
        return 'a check failed'
    if is_release_pr(pr):
        return f'release pull request open for {age:.0f} h' if age > RELEASE_STALL_H else None
    if checks == 'success' and idle > GREEN_STALL_H:
        return f'green but not merged for {idle:.0f} h'
    return None


# ------------------------------------------------------------------ hunt findings that need an idea file

def split_front(text):
    m = ideas_mod.FRONT.match(text)
    meta = {}
    if not m:
        return meta, text
    key = None
    for line in m.group(1).splitlines():
        if line.startswith('- ') and key:
            meta.setdefault(key, [])
            if isinstance(meta[key], list):
                meta[key].append(line[2:].strip().strip("'\""))
        elif ':' in line and not line.startswith(' '):
            key, v = line.split(':', 1)
            key, v = key.strip(), v.strip().strip("'\"")
            meta[key] = v if v else []
    return meta, text[m.end():]


def covered(ideas):
    """Finding ids that an idea file not yet released names in its `findings:` line. (A switched-off idea still covers its finding. An open finding whose only
    ideas have shipped on is either closed by finding_changes or was reopened because the fix did not hold: then it needs
    a new idea.)"""
    out = set()
    for i in ideas.values():
        if i['status'] != 'released' or i.get('ships_off'):
            out |= set(re.findall(r'F-\d{4}', str(i.get('findings', ''))))
    return out


def findings_needing_ideas(findings, ideas, open_prs):
    """Open findings seen in two or more searches, about DIPLO, with no idea file yet: [finding meta]."""
    have = covered(ideas) | {fid for fid, what, _, _ in finding_changes(findings, ideas) if what == 'close'}
    pending = set()
    for pr in open_prs:
        pending |= set(re.findall(r'F-\d{4}', pr.get('title', '')))
    out = []
    for f in findings:
        fid = f.get('id', '')
        try:
            n = int(f.get('seen_count') or 0)
        except ValueError:
            n = 0
        if f.get('status') != 'open' or n < 2 or str(f.get('gate', '')).strip() in SKIP_GATES:
            continue
        if fid in have or fid in pending or (f.get('fix') and f['fix'] not in ([], '') and not f.get('reopened')):
            continue
        out.append(f)
    return sorted(out, key=lambda f: f['id'])


def slug_for(title, taken):
    s = re.sub(r'[^a-z0-9]+', '-', re.sub(r"'", '', title.lower())).strip('-')
    s = '-'.join(s.split('-')[:7]) or 'finding'
    base, n = s, 2
    while f'{s}.md' in taken:
        s, n = f'{base}-{n}', n + 1
    return s


def draft_idea(meta, body, today):
    """The text of a new docs/ideas file for a finding. The first paragraph is a plain placeholder the steward run
    rewrites in plain words before opening the pull request; the evidence is the finding's own lines."""
    fid, title = meta['id'], meta.get('title', meta['id'])
    seen = meta.get('seen_in') or []
    seen = seen if isinstance(seen, list) else [seen]
    links = ', '.join(f'[{s}](https://github.com/derek/transit-trials/tree/main/searches/{s})' for s in seen)
    evidence = '\n'.join(f'  {line}' if line.strip() else '' for line in body.strip().splitlines())
    clean_title = re.sub(r'\s+', ' ', title).strip()
    return f"""---
title: {clean_title}
status: idea
kind: science
findings: {fid}
history: new, {today}, opened by the steward from hunt finding {fid} (seen in {len(seen)} searches)
---

PLAIN SUMMARY: one paragraph, for someone who is not an astronomer, on what goes wrong and what a fix would change.

- **Evidence.** Hunt finding [{fid}](https://github.com/derek/transit-trials/blob/main/hunts/findings/{fid}.md),
  seen in {len(seen)} searches: {links}. What the hunts measured:

{evidence}

- **Success.** To be set before any grading: the number that says a fix worked, on a sealed blind set, with no rise
  in false alarms on upside-down light curves.
- **Needs** a new frozen cutoff or config file and the deep scorecard if it changes how a signal is judged.
  Fix what recurs: nothing is tuned to one star.
- **Size** not estimated yet.
"""


def revisits(ideas, findings, last_counts):
    """Shelved ideas whose linked finding has a higher seen_count than at the last report:
    [(idea path, finding id, old count, new count)]. A finding never counted before is recorded silently."""
    counts = {f.get('id'): int(f.get('seen_count') or 0) for f in findings}
    out = []
    for p, i in sorted(ideas.items()):
        if i['status'] != 'shelved':
            continue
        for fid in re.findall(r'F-\d{4}', str(i.get('findings', ''))):
            old, new = (last_counts or {}).get(fid), counts.get(fid)
            if old is not None and new is not None and new > old:
                out.append((p, fid, old, new))
    return out


# ------------------------------------------------------------------ the report

def build_report(roadmap, ideas, shipped, open_prs, pr_files, pr_checks, findings, state, now, rehearse=False,
                 pr_runs=None, pr_red=None):
    """`rehearse` answers "what would a free slot start?": START is worked out as if one slot were free. A rehearsal
    is marked in the report and is never recorded in the state file."""
    started = (state or {}).get('started', {})
    nudged = (state or {}).get('nudged', {})
    diplo_prs = [p for r, p in open_prs if r == 'derek/diplo']
    flight = in_flight(ideas, diplo_prs, pr_files.get('derek/diplo', {}), started, shipped, now)
    waiting = waiting_to_ship(ideas, diplo_prs, pr_files.get('derek/diplo', {}), flight)
    building = len(flight) - len(waiting)
    held = {pr['number']: pr for pr in diplo_prs if parked(pr)}
    parked_ideas = {p for p, i in ideas.items() if i.get('pr') in held}
    for n in held:       # a held draft that edits an idea file parks that idea too: never start it a second time
        parked_ideas |= {f for f in pr_files.get('derek/diplo', {}).get(n, ()) if f in ideas}
    starts = to_start(roadmap, ideas, flight, max(LIMIT, building + 1) if rehearse else LIMIT, waiting, parked_ideas)
    nudges = []
    ignore = set((state or {}).get('ignore', []))
    for repo, pr in open_prs:
        if f"{repo}#{pr['number']}" in ignore:
            continue
        why = stuck(repo, pr, pr_files.get(repo, {}).get(pr['number'], ()),
                    pr_checks.get(repo, {}).get(pr['number'], 'none'), now,
                    ((pr_runs or {}).get(repo) or {}).get(pr['number']),
                    ((pr_red or {}).get(repo) or {}).get(pr['number']))
        if not why:
            continue
        key = f"{repo}#{pr['number']}:{re.sub(r'\s*\d+ min.*$', '', why.split(' for ')[0])}"
        last = hours_since(nudged.get(key), now)
        wait = RENUDGE_DEREK_H if 'Derek' in why else RENUDGE_H
        if last is not None and last < wait:
            continue
        nudges.append({'key': key, 'repo': repo, 'number': pr['number'], 'title': pr.get('title', ''),
                       'url': pr.get('html_url', f"https://github.com/{repo}/pull/{pr['number']}"), 'why': why,
                       'needs_derek': 'Derek' in why})
    books = bookkeeping(ideas, shipped)
    counts = {f['id']: int(f.get('seen_count') or 0) for f in findings if f.get('id')}
    stalls = []
    for p, h in stalled_starts(ideas, flight, started, now):
        key = f'stalled-start:{p}'
        last = hours_since(nudged.get(key), now)
        if last is None or last >= RENUDGE_DEREK_H:
            stalls.append({'key': key, 'idea': p, 'hours': round(h)})
    promote = to_promote(roadmap, ideas, counts, shipped)
    fchanges = finding_changes(findings, ideas)
    again = revisits(ideas, findings, (state or {}).get('seen_counts'))
    new = findings_needing_ideas(findings, ideas, [p for r, p in open_prs if r == 'derek/diplo'])
    checks_wrong = self_check(roadmap, ideas, open_prs, state, now)
    since_review = hours_since((state or {}).get('last_review'), now)
    review = bool(checks_wrong) or (since_review is not None and since_review >= REVIEW_EVERY_H)
    return {'time': now.isoformat(timespec='seconds'), 'limit': LIMIT, 'rehearsal': bool(rehearse),
            'self_check': checks_wrong, 'daily_review': review,
            'building': building,
            'in_flight': [{'idea': p, 'why': w, 'waiting_to_ship': waiting.get(p)} for p, w in sorted(flight.items())],
            'start': [{'idea': p, 'title': t, 'code_name': c,
                       'message': start_message(p, t, c, building + n, LIMIT)} for n, (p, t, c) in enumerate(starts)],
            'nudge': nudges,
            'bookkeeping': [{'idea': p, 'code_name': n, 'version': v} for p, n, v in books],
            'stalled_start': stalls,
            'promote': [{'idea': p, 'evidence': e} for p, e in promote[:1]],   # one roadmap pull request per hour
            'findings': [{'finding': f, 'change': w, 'version': v, 'seen_count': n} for f, w, v, n in fchanges],
            'revisit': [{'idea': p, 'finding': f, 'was': a, 'now': b} for p, f, a, b in again],
            'seen_counts': {f['id']: int(f.get('seen_count') or 0) for f in findings if f.get('id')},
            'new_ideas': [{'finding': f['id'], 'title': f.get('title', ''), 'seen_count': f.get('seen_count')}
                          for f in new[:1]],   # one new idea pull request per hour at most
            'new_ideas_waiting': max(0, len(new) - 1)}


REVIEW_QUESTION = ('Ask yourself: does anything look wrong, missing or stuck that this report cannot see (a check that '
                   'never started, a release that has not moved, a thread that went quiet, a number that looks too '
                   'round or too small)? Look into it with `gh api`, then tell the coordinator what you found and a '
                   'suggested fix. If nothing looks wrong, say nothing.')


def self_check(roadmap, ideas, open_prs, state, now):
    """Signs that the steward itself, not the project, has gone wrong: a quiet report that would be quiet by accident."""
    out = []
    if not open_prs:
        out.append('no open pull requests in either repository (is GitHub answering with an empty list?)')
    if not ideas:
        out.append('no idea files were read from the DIPLO checkout')
    if not [r for r in ideas_mod.glance(roadmap) if r[0] in ('Now', 'Next')]:
        out.append("ROADMAP.md has no Now or Next rows (did its table format change?)")
    last = hours_since((state or {}).get('last_ok'), now)
    if last is not None and last > STALE_REPORT_H:
        out.append(f'the last good report was {last:.0f} h ago: hourly runs were missed')
    return out


def quiet(report):
    return not (report.get('self_check') or report.get('daily_review') or report['start'] or report['nudge'] or report['bookkeeping'] or report['new_ideas']
                or report['revisit'] or report['stalled_start'] or report['promote'] or report['findings'])


def slots_line(report):
    n_wait = sum(1 for x in report['in_flight'] if x.get('waiting_to_ship'))
    building = report.get('building', len(report['in_flight']) - n_wait)
    return (f"{building} of {report['limit']} science slots in use"
            + (f"; {n_wait} more built and waiting to ship" if n_wait else ''))


def markdown(report):
    if quiet(report):
        return f"STEWARD: quiet ({slots_line(report)})"
    head = 'REHEARSAL, nothing recorded: START below is what a free slot would start' if report.get('rehearsal') \
        else 'action'
    out = [f"STEWARD: {head} ({slots_line(report)})", '', '## In flight']
    out += [f"- {x['idea']}: {x['why']}"
            + (f" (built: #{x['waiting_to_ship']} is ready and waiting to ship, so it uses no slot)"
               if x.get('waiting_to_ship') else '')
            for x in report['in_flight']] or ['- none']
    if report['start']:
        out += ['', '## START']
        for x in report['start']:
            out += [f"- {x['idea']}: {x['title']} (code name: {x['code_name'] or 'none yet, pick one'})",
                    '  Message for the coordinator, word for word:', '']
            out += ['  > ' + line if line else '  >' for line in x.get('message', '').splitlines()]
    if report.get('self_check'):
        out += ['', '## SELF-CHECK (the steward itself may be wrong)']
        out += [f'- {x}' for x in report['self_check']]
    if report.get('daily_review'):
        out += ['', '## REVIEW', REVIEW_QUESTION]
    if report['nudge']:
        out += ['', '## NUDGE']
        out += [f"- {x['url']} {x['title']}: {x['why']}" for x in report['nudge']]
    if report['bookkeeping']:
        out += ['', '## BOOKKEEPING']
        out += [f"- {x['idea']}: shipped as {x['version']} \"{x['code_name']}\", file not marked released"
                for x in report['bookkeeping']]
    if report['stalled_start']:
        out += ['', '## STALLED START']
        out += [f"- {x['idea']}: thread asked for {x['hours']} h ago, no pull request yet" for x in report['stalled_start']]
    if report['promote']:
        out += ['', '## PROMOTE']
        out += [f"- {x['idea']}: move to Next (hunt evidence: seen {x['evidence']}x)" for x in report['promote']]
    if report['findings']:
        out += ['', '## FINDINGS']
        out += [f"- {x['finding']}: {x['change']} (DIPLO {x['version']}, seen {x['seen_count']}x)" for x in report['findings']]
    if report['revisit']:
        out += ['', '## REVISIT']
        out += [f"- {x['idea']} (shelved): finding {x['finding']} seen {x['now']}x, was {x['was']}x at the last report"
                for x in report['revisit']]
    if report['new_ideas']:
        out += ['', '## NEW IDEA']
        out += [f"- {x['finding']} (seen {x['seen_count']}x): {x['title']}" for x in report['new_ideas']]
        if report['new_ideas_waiting']:
            out.append(f"- {report['new_ideas_waiting']} more wait for later hours")
    return '\n'.join(out)


def update_state(state, report, now):
    state = dict(state or {})
    state.setdefault('started', {})
    state.setdefault('nudged', {})
    for x in report['start']:
        state['started'][x['idea']] = now.isoformat(timespec='seconds')
    for x in report['nudge'] + report.get('stalled_start', []):
        state['nudged'][x['key']] = now.isoformat(timespec='seconds')
    state['seen_counts'] = dict(report.get('seen_counts') or {})
    state['last_ok'] = now.isoformat(timespec='seconds')
    if report.get('daily_review') or not state.get('last_review'):
        state['last_review'] = now.isoformat(timespec='seconds')
    old = [k for k, v in state['nudged'].items() if (hours_since(v, now) or 0) > 7 * 24]
    for k in old:
        del state['nudged'][k]
    return state


# ------------------------------------------------------------------ loaders (network: gh api)

def gh(path):
    out = subprocess.run(['gh', 'api', path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def gh_pages(path, pages=5):
    got = []
    sep = '&' if '?' in path else '?'
    for n in range(1, pages + 1):
        page = gh(f'{path}{sep}per_page=100&page={n}')
        got += page
        if len(page) < 100:
            break
    return got


def load_findings(tt=ROOT):
    d = os.path.join(tt, 'hunts', 'findings')
    out = []
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if re.fullmatch(r'F-\d{4}\.md', name):
            meta, body = split_front(open(os.path.join(d, name)).read())
            meta['body'] = body
            out.append(meta)
    return out


RELEASE_GATES = ('release checks', 'trackway', 'deep scorecard')     # DIPLO's required statuses on a release pull request


def red_gates(statuses, now):
    """Commit statuses (newest first, as GitHub lists them) -> {gate name: hours its newest state has been
    failure/error}. Check runs do not show these: Trackway and the deep scorecard are statuses, which is why a red
    Trackway on release 0.17.0 sat unnoticed for nine hours."""
    seen, out = set(), {}
    for s in statuses or []:
        c = s.get('context')
        if c in RELEASE_GATES and c not in seen:
            seen.add(c)
            if s.get('state') in ('failure', 'error'):
                out[c] = hours_since(s.get('updated_at') or s.get('created_at'), now) or 0
    return out


def gather(diplo, tt=ROOT):
    roadmap = open(os.path.join(diplo, 'ROADMAP.md')).read()
    ideas = load_ideas(diplo)
    shipped = shipped_names(r.get('name', '') for r in gh_pages('repos/derek/diplo/releases', 1))
    open_prs, files, checks, run_probs, red = [], {}, {}, {}, {}
    for repo in REPOS:
        for pr in gh_pages(f'repos/{repo}/pulls?state=open', 2):
            open_prs.append((repo, pr))
            if repo == 'derek/diplo' or not pr.get('draft'):
                files.setdefault(repo, {})[pr['number']] = [f['filename'] for f in
                                                           gh_pages(f"repos/{repo}/pulls/{pr['number']}/files", 3)]
            runs = gh(f"repos/{repo}/commits/{pr['head']['sha']}/check-runs?per_page=100").get('check_runs', [])
            checks.setdefault(repo, {})[pr['number']] = checks_state(runs)
            wf = gh(f"repos/{repo}/actions/runs?head_sha={pr['head']['sha']}&per_page=100").get('workflow_runs', [])
            for r in wf:      # a queued run's jobs are only fetched when it has waited long enough to matter
                if r.get('status') in ('queued', 'waiting', 'pending') and \
                        (hours_since(r.get('created_at'), now_utc()) or 0) * 60 > QUEUED_STALL_MIN:
                    r['job_count'] = gh(f"repos/{repo}/actions/runs/{r['id']}/jobs?per_page=1").get('total_count', 0)
            if is_release_pr(pr):
                sts = gh(f"repos/{repo}/commits/{pr['head']['sha']}/statuses?per_page=100")
                got = red_gates(sts, now_utc())
                if got:
                    red.setdefault(repo, {})[pr['number']] = got
            problem = run_problem(wf, now_utc())
            if problem:
                run_probs.setdefault(repo, {})[pr['number']] = problem
    return roadmap, ideas, shipped, open_prs, files, checks, load_findings(tt), run_probs, red


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('report')
    r.add_argument('--diplo', required=True, help='a checkout of derek/diplo (ROADMAP.md, docs/ideas)')
    r.add_argument('--state', help='JSON file: what the steward started and nudged, and when')
    r.add_argument('--update-state', action='store_true', help='record this report in --state')
    r.add_argument('--json', action='store_true')
    r.add_argument('--rehearse', action='store_true',
                   help='show what START would do if a slot were free; never records anything')
    sm = sub.add_parser('start-message', help='print the START message for one idea file')
    sm.add_argument('idea', help='docs/ideas/<file>.md')
    sm.add_argument('--diplo', required=True)
    sm.add_argument('--in-use', type=int, default=LIMIT - 1, help='slots in use, for the first sentence')
    d = sub.add_parser('draft-idea')
    d.add_argument('finding')
    d.add_argument('--diplo', required=True)
    fc = sub.add_parser('findings', help='close findings whose fix shipped, reopen ones seen again')
    fc.add_argument('--diplo', required=True)
    fc.add_argument('--apply', action='store_true', help='edit hunts/findings files (else only list)')
    a = ap.parse_args(argv)
    now = now_utc()
    if a.cmd == 'findings':
        ch = finding_changes(load_findings(), load_ideas(a.diplo))
        for fid, what, v, n in ch:
            print(f'{fid}: {what} (DIPLO {v}, seen {n}x)')
        if a.apply and ch:
            apply_finding_changes(ch)
        return 0
    if a.cmd == 'draft-idea':
        f = next((x for x in load_findings() if x.get('id') == a.finding), None)
        if not f:
            sys.exit(f'{a.finding}: no such finding in hunts/findings')
        taken = set(os.listdir(os.path.join(a.diplo, ideas_mod.IDEAS_DIR)))
        slug = slug_for(f.get('title', a.finding), taken)
        path = os.path.join(a.diplo, ideas_mod.IDEAS_DIR, f'{slug}.md')
        with open(path, 'w') as fh:
            fh.write(draft_idea(f, f['body'], now.strftime('%-d %b %Y')))
        print(f'{ideas_mod.IDEAS_DIR}/{slug}.md')
        return 0
    if a.cmd == 'start-message':
        roadmap = open(os.path.join(a.diplo, 'ROADMAP.md')).read()
        i = ideas_mod.load(a.diplo).get(os.path.normpath(a.idea))
        if not i:
            sys.exit(f'{a.idea}: no such idea file in {a.diplo}')
        title = next((ideas_mod.plain_title(what) for _, what, _, path in ideas_mod.glance(roadmap)
                      if path == i['path']), i.get('title', i['path']))
        print(start_message(i['path'], title, i.get('code_name'), a.in_use))
        return 0
    state = {}
    if a.state and os.path.exists(a.state):
        state = json.load(open(a.state))
    try:
        roadmap, ideas, shipped, open_prs, files, checks, findings, run_probs, red = gather(a.diplo)
    except (subprocess.CalledProcessError, OSError, ValueError) as e:      # GitHub or the checkout did not answer
        print(f'STEWARD: SELF-CHECK, the report could not be built ({type(e).__name__}: '
              f'{(getattr(e, "stderr", None) or e)!s:.200}). Try once more after a minute; if it fails again tell the '
              'coordinator, because a silent steward looks the same as a quiet one.')
        return 2
    report = build_report(roadmap, ideas, shipped, open_prs, files, checks, findings, state, now, rehearse=a.rehearse,
                          pr_runs=run_probs, pr_red=red)
    print(json.dumps(report, indent=1) if a.json else markdown(report))
    if a.state and a.update_state and not a.rehearse:
        os.makedirs(os.path.dirname(os.path.abspath(a.state)), exist_ok=True)
        with open(a.state, 'w') as fh:
            json.dump(update_state(state, report, now), fh, indent=1)
    return 0

if __name__ == '__main__':
    sys.exit(main())
