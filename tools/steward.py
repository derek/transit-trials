#!/usr/bin/env python3
"""The steward: what DIPLO's science line needs next, checked once an hour (docs/STEWARD.md).

It lives here, not in DIPLO, because it is about how this project runs its work; DIPLO stays a tool (Derek, 6 Dec
2026). It only reads DIPLO's ROADMAP.md and docs/ideas/ files from a checkout of derek/diplo.

In plain words: releasing is automatic, but nothing used to start the next science item or notice a stuck pull
request until someone happened to look. An hourly scheduled task in the Transit Trials project runs this script
first. When it prints `STEWARD: quiet` the run stops at once (that is most hours, so most runs cost very little).
Otherwise it lists what to do, and the run does it:

- **START**: fewer than LIMIT science items are in flight, so the top Next item that is not in flight yet should get
  its own science thread ("{Codename}: ..."). The run asks the project coordinator to open it.
- **NUDGE**: a pull request is stuck: green but unmerged for more than 3 hours, a failed check, a release pull
  request open for more than 6 hours, a workflow-file change that only Derek can merge, a draft with no push for
  2 days.
- **BOOKKEEPING**: an idea shipped (its code name is in a GitHub release title) but its file still says otherwise.
- **REVISIT**: a finding linked to a shelved idea was seen again since the last report, so the shelved idea may be
  worth a redesign (the coordinator decides; nothing is started).
- **NEW IDEA**: a Transit Trials hunt finding (hunts/findings/F-NNNN.md) has been seen in two or more searches and no
  idea file covers it yet (`findings:` in an idea file, or the finding's own `fix:`). `draft-idea` writes the file.

The script never merges, closes or edits a pull request, and never starts anything itself. It reads GitHub with
`gh api` (REST), so it works in any Claude session and on any computer with the GitHub CLI. Pure functions below
the loaders are tested offline in tests/test_steward.py.

    python3 tools/steward.py report --diplo ../diplo [--state FILE] [--update-state] [--json]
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

LIMIT = 3                     # science items in flight at once (Derek's token cut, 6 Dec 2026: two or three)
GREEN_STALL_H = 3             # a green, ready pull request should have merged within this
RELEASE_STALL_H = 6           # a release pull request runs Trackway and the scorecard; longer than this is stuck
DRAFT_IDLE_H = 48             # a science draft with no push for this long has stalled
RENUDGE_H = 12                # the same nudge again only after this long
RENUDGE_DEREK_H = 24          # ... and a nudge only Derek can act on, once a day
STARTED_KEEP_H = 48           # a started item counts as in flight this long, until its pull request opens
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


def builds_something(files):
    """Does a pull request change more than the roadmap and docs? (A docs-only pull request that edits idea files,
    such as roadmap bookkeeping or a new idea, is not building one.)"""
    return any(not (f.startswith('docs/') or f in ('ROADMAP.md', 'README.md', 'CHANGELOG.md')) for f in files)


def in_flight(ideas, open_prs, pr_files, started, shipped, now):
    """The science ideas being built now: {path: why}. An idea is in flight when it is a science idea that has not
    shipped and (a) its file says status now, (b) its `pr:` is an open pull request, (c) an open, non-release pull
    request in derek/diplo edits its file and changes more than docs, or (d) the steward started it less than STARTED_KEEP_H hours ago."""
    open_nums = {pr['number'] for pr in open_prs}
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
        if is_release_pr(pr) or not builds_something(files):
            continue
        for f in files:
            if f.startswith(ideas_mod.IDEAS_DIR + '/') and science(f) and f not in out:
                out[f] = f"pull request #{pr['number']} edits it"
    for p, when in (started or {}).items():
        h = hours_since(when, now)
        if science(p) and p not in out and h is not None and h < STARTED_KEEP_H:
            out[p] = f'started by the steward {h:.0f} h ago'
    return out


def to_start(roadmap, ideas, flight, limit=LIMIT):
    """The Next items to start now, in roadmap order: as many as there are free slots."""
    free = limit - len(flight)
    if free <= 0:
        return []
    picks = []
    for stage, what, state, path in ideas_mod.glance(roadmap):
        if stage != 'Next' or not path or path in flight:
            continue
        i = ideas.get(path)
        if not i or i['kind'] != 'science' or i['status'] in ('released', 'shelved', 'done', 'watch'):
            continue
        picks.append((path, ideas_mod.plain_title(what), i.get('code_name')))
        if len(picks) == free:
            break
    return picks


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


def stuck(repo, pr, files, checks, now):
    """Why this open pull request needs a nudge, or None."""
    labels = {lb['name'] for lb in pr.get('labels', [])}
    if 'hold' in labels:
        return None
    idle = hours_since(pr.get('updated_at'), now) or 0
    age = hours_since(pr.get('created_at'), now) or 0
    if pr.get('draft'):
        if repo == 'derek/diplo' and idle > DRAFT_IDLE_H:
            return f'draft with no activity for {idle:.0f} h'
        return None
    if any(f.startswith('.github/workflows/') for f in files):
        return 'changes a workflow file: only Derek can merge it'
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
    """Finding ids that some idea file names in its `findings:` line."""
    out = set()
    for i in ideas.values():
        out |= set(re.findall(r'F-\d{4}', str(i.get('findings', ''))))
    return out


def findings_needing_ideas(findings, ideas, open_prs):
    """Open findings seen in two or more searches, about DIPLO, with no idea file yet: [finding meta]."""
    have = covered(ideas)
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
        if fid in have or fid in pending or (f.get('fix') and f['fix'] not in ([], '')):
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

def build_report(roadmap, ideas, shipped, open_prs, pr_files, pr_checks, findings, state, now):
    started = (state or {}).get('started', {})
    nudged = (state or {}).get('nudged', {})
    flight = in_flight(ideas, [p for r, p in open_prs if r == 'derek/diplo'],
                       pr_files.get('derek/diplo', {}), started, shipped, now)
    starts = to_start(roadmap, ideas, flight)
    nudges = []
    for repo, pr in open_prs:
        why = stuck(repo, pr, pr_files.get(repo, {}).get(pr['number'], ()),
                    pr_checks.get(repo, {}).get(pr['number'], 'none'), now)
        if not why:
            continue
        key = f"{repo}#{pr['number']}:{why.split(' for ')[0]}"
        last = hours_since(nudged.get(key), now)
        wait = RENUDGE_DEREK_H if 'Derek' in why else RENUDGE_H
        if last is not None and last < wait:
            continue
        nudges.append({'key': key, 'repo': repo, 'number': pr['number'], 'title': pr.get('title', ''),
                       'url': pr.get('html_url', f"https://github.com/{repo}/pull/{pr['number']}"), 'why': why,
                       'needs_derek': 'Derek' in why})
    books = bookkeeping(ideas, shipped)
    again = revisits(ideas, findings, (state or {}).get('seen_counts'))
    new = findings_needing_ideas(findings, ideas, [p for r, p in open_prs if r == 'derek/diplo'])
    return {'time': now.isoformat(timespec='seconds'), 'limit': LIMIT,
            'in_flight': [{'idea': p, 'why': w} for p, w in sorted(flight.items())],
            'start': [{'idea': p, 'title': t, 'code_name': c} for p, t, c in starts],
            'nudge': nudges,
            'bookkeeping': [{'idea': p, 'code_name': n, 'version': v} for p, n, v in books],
            'revisit': [{'idea': p, 'finding': f, 'was': a, 'now': b} for p, f, a, b in again],
            'seen_counts': {f['id']: int(f.get('seen_count') or 0) for f in findings if f.get('id')},
            'new_ideas': [{'finding': f['id'], 'title': f.get('title', ''), 'seen_count': f.get('seen_count')}
                          for f in new[:1]],   # one new idea pull request per hour at most
            'new_ideas_waiting': max(0, len(new) - 1)}


def quiet(report):
    return not (report['start'] or report['nudge'] or report['bookkeeping'] or report['new_ideas']
                or report['revisit'])


def markdown(report):
    if quiet(report):
        return f"STEWARD: quiet ({len(report['in_flight'])} of {report['limit']} science slots in use)"
    out = [f"STEWARD: action ({len(report['in_flight'])} of {report['limit']} science slots in use)", '',
           '## In flight']
    out += [f"- {x['idea']}: {x['why']}" for x in report['in_flight']] or ['- none']
    if report['start']:
        out += ['', '## START']
        out += [f"- {x['idea']}: {x['title']} (code name: {x['code_name'] or 'none yet, pick one'})"
                for x in report['start']]
    if report['nudge']:
        out += ['', '## NUDGE']
        out += [f"- {x['url']} {x['title']}: {x['why']}" for x in report['nudge']]
    if report['bookkeeping']:
        out += ['', '## BOOKKEEPING']
        out += [f"- {x['idea']}: shipped as {x['version']} \"{x['code_name']}\", file not marked released"
                for x in report['bookkeeping']]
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
    for x in report['nudge']:
        state['nudged'][x['key']] = now.isoformat(timespec='seconds')
    state['seen_counts'] = dict(report.get('seen_counts') or {})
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


def gather(diplo, tt=ROOT):
    roadmap = open(os.path.join(diplo, 'ROADMAP.md')).read()
    ideas = ideas_mod.load(diplo)
    shipped = shipped_names(r.get('name', '') for r in gh_pages('repos/derek/diplo/releases', 1))
    open_prs, files, checks = [], {}, {}
    for repo in REPOS:
        for pr in gh_pages(f'repos/{repo}/pulls?state=open', 2):
            open_prs.append((repo, pr))
            if repo == 'derek/diplo' or not pr.get('draft'):
                files.setdefault(repo, {})[pr['number']] = [f['filename'] for f in
                                                           gh_pages(f"repos/{repo}/pulls/{pr['number']}/files", 3)]
            if not pr.get('draft'):
                runs = gh(f"repos/{repo}/commits/{pr['head']['sha']}/check-runs?per_page=100").get('check_runs', [])
                checks.setdefault(repo, {})[pr['number']] = checks_state(runs)
    return roadmap, ideas, shipped, open_prs, files, checks, load_findings(tt)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('report')
    r.add_argument('--diplo', required=True, help='a checkout of derek/diplo (ROADMAP.md, docs/ideas)')
    r.add_argument('--state', help='JSON file: what the steward started and nudged, and when')
    r.add_argument('--update-state', action='store_true', help='record this report in --state')
    r.add_argument('--json', action='store_true')
    d = sub.add_parser('draft-idea')
    d.add_argument('finding')
    d.add_argument('--diplo', required=True)
    a = ap.parse_args(argv)
    now = now_utc()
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
    state = {}
    if a.state and os.path.exists(a.state):
        state = json.load(open(a.state))
    roadmap, ideas, shipped, open_prs, files, checks, findings = gather(a.diplo)
    report = build_report(roadmap, ideas, shipped, open_prs, files, checks, findings, state, now)
    print(json.dumps(report, indent=1) if a.json else markdown(report))
    if a.state and a.update_state and (not quiet(report) or report['seen_counts'] != state.get('seen_counts')):
        os.makedirs(os.path.dirname(os.path.abspath(a.state)), exist_ok=True)
        with open(a.state, 'w') as fh:
            json.dump(update_state(state, report, now), fh, indent=1)
    return 0

if __name__ == '__main__':
    sys.exit(main())
