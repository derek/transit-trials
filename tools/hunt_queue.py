#!/usr/bin/env python3
"""The hunt queue: one small file per lead, hunch and test-improvement finding, in hunts/ (replaces the ledger).

In plain words: until 6 Dec 2026 every hourly hunt read and edited one big shared file in the project folder
(/mnt/project-files/hourly-searches/LEDGER.md, about 300 KB, no history, last write wins). It held the work queue,
the finished searches, the hunches and the suggested test improvements all at once. Now each of those is one small
file in this repository, so every change has history and goes through a pull request, and a hunt reads about 2 KB:

    hunts/queue/Q-NNNN.md      one search or follow-up to run (status open / running / done / dropped)
    hunts/hunches/H-NNNN.md    one hunch lead, with its TEST and HELD UP IF (written before anyone tests it)
    hunts/findings/F-NNNN.md   one suggested test improvement, with the searches that saw it (seen_count)
    hunts/claims/C-NNNN.md     a run's claim on a curiosity (the curiosities themselves stay in site/content/curiosities.yaml)

The list of finished searches is not kept by hand any more: `done` builds it from searches/TTS-*/README.md.
Rules for hourly runs: ops/hourly/RUNBOOK.md. Layout and fields: hunts/README.md.

    python3 tools/hunt_queue.py next [--hour H]          # what this hour's slot takes (2 / 1 / 1 split)
    python3 tools/hunt_queue.py claim ID --session S --pr  # claim it with a small pull request "claim: ID"
    python3 tools/hunt_queue.py finish ID --session S --search TTS-NNNN --result "..." [--verdict "held up"]
    python3 tools/hunt_queue.py new queue|hunch|finding ...  # add a file with the next free id
    python3 tools/hunt_queue.py seen F-NNNN --search TTS-NNNN --note "numbers"   # add this run's numbers to a finding
    python3 tools/hunt_queue.py list [queue|hunches|findings] [--all]
    python3 tools/hunt_queue.py done [--last N]           # finished searches, newest last, from the README files
    python3 tools/hunt_queue.py overview                  # Queue + open hunches + findings, for Astrobot and the review
    python3 tools/hunt_queue.py check                     # exit 1 on a malformed file (CI runs it)

A claim is a pull request titled "claim: ID" that sets the file to `running` and records the session. Two runs that
claim the same file at once both open one; the lower pull request number wins and the other closes its own and picks
again. A `running` file whose newest claim is older than STALE_HOURS is free again (a paused or dead run).
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUNTS = os.path.join(ROOT, 'hunts')
REPO = 'derek/transit-trials'
KINDS = {'queue': 'Q', 'hunches': 'H', 'findings': 'F'}
STATUSES = {
    'queue': ('open', 'running', 'done', 'dropped'),
    'hunches': ('open', 'running', 'done', 'dropped'),
    'findings': ('open', 'fixing', 'done', 'dropped'),
}
SLOTS = ('rerun', 'follow-up', 'queue', 'nasa-leftovers')
VERDICTS = ('held up', 'did not hold up', 'inconclusive')
STALE_HOURS = 3
REQUIRED = {
    'queue': ('id', 'title', 'status', 'slot', 'who', 'priority', 'added'),
    'hunches': ('id', 'status', 'size', 'raised_by', 'added'),
    'findings': ('id', 'title', 'status', 'seen_in', 'seen_count'),
}
ID_RE = {'queue': r'Q-\d{4}', 'hunches': r'H-\d{4,6}', 'findings': r'F-\d{4}'}
FM = re.compile(r'\A---\n(.*?)\n---\n?(.*)\Z', re.S)


# ---------------------------------------------------------------- files
def split(text):
    m = FM.match(text)
    if not m:
        raise ValueError('no front matter (the file must start with ---)')
    meta = yaml.safe_load(m.group(1)) or {}
    if not isinstance(meta, dict):
        raise ValueError('front matter is not a mapping')
    return meta, m.group(2)


def dump(meta, body):
    head = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000).strip()
    return '---\n' + head + '\n---\n' + body.lstrip('\n')


def kind_of(item_id):
    for k, p in KINDS.items():
        if re.fullmatch(ID_RE[k], item_id):
            return k
    raise SystemExit(f'not a queue, hunch or finding id: {item_id}')


def path_of(item_id, root=HUNTS):
    return os.path.join(root, kind_of(item_id), item_id + '.md')


def load(kind, root=HUNTS):
    out = []
    for p in sorted(glob.glob(os.path.join(root, kind, '*.md'))):
        if os.path.basename(p).upper() == 'README.MD':
            continue
        with open(p, encoding='utf-8') as fh:
            meta, body = split(fh.read())
        meta['_path'], meta['_body'] = p, body
        out.append(meta)
    return out


def save(item):
    meta = {k: v for k, v in item.items() if not k.startswith('_')}
    with open(item['_path'], 'w', encoding='utf-8') as fh:
        fh.write(dump(meta, item['_body']))


def get(item_id, root=HUNTS):
    p = path_of(item_id, root)
    if not os.path.exists(p):
        raise SystemExit(f'{item_id}: no file {os.path.relpath(p, ROOT)}')
    with open(p, encoding='utf-8') as fh:
        meta, body = split(fh.read())
    meta['_path'], meta['_body'] = p, body
    return meta


def next_id(kind, root=HUNTS):
    prefix = KINDS[kind]
    nums = [int(m.group(1)) for p in glob.glob(os.path.join(root, kind, prefix + '-*.md'))
            for m in [re.fullmatch(prefix + r'-(\d{4})\.md', os.path.basename(p))] if m]
    return f'{prefix}-{(max(nums) if nums else 0) + 1:04d}'


# ---------------------------------------------------------------- claims
def utcnow():
    return dt.datetime.now(dt.timezone.utc)


def stamp(t=None):
    return (t or utcnow()).strftime('%Y-%m-%dT%H:%MZ')


def last_claim(item):
    claims = item.get('claims') or []
    if not claims:
        return None
    c = str(claims[-1]).split()
    try:
        t = dt.datetime.strptime(c[0], '%Y-%m-%dT%H:%MZ').replace(tzinfo=dt.timezone.utc)
    except (ValueError, IndexError):
        t = None
    return {'time': t, 'session': c[1] if len(c) > 1 else '', 'text': str(claims[-1])}


def is_free(item, now=None):
    """Open, or running on a claim older than STALE_HOURS (the run that claimed it was paused or died)."""
    if item.get('status') == 'open':
        return True
    if item.get('status') == 'running':
        lc = last_claim(item)
        return bool(lc and lc['time'] and (now or utcnow()) - lc['time'] > dt.timedelta(hours=STALE_HOURS))
    return False


def open_claim_prs(offline=False):
    """{id: [pr numbers]} for open pull requests titled "claim: ID". Empty (with a note) when GitHub can't be read."""
    if offline:
        return {}
    try:
        out = subprocess.run(['gh', 'api', f'repos/{REPO}/pulls?state=open&per_page=100'],
                             capture_output=True, text=True, timeout=60)
        prs = json.loads(out.stdout) if out.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        prs = None
    if prs is None:
        print('note: open pull requests could not be read; claim PRs not checked', file=sys.stderr)
        return {}
    res = {}
    for pr in prs:
        m = re.match(r'claim:\s*([QHC]-\d{4,6})\b', pr.get('title') or '')
        if m:
            res.setdefault(m.group(1), []).append(pr['number'])
    return res


def claim_local(item, session, when=None):
    if not is_free(item, when):
        lc = last_claim(item)
        raise SystemExit(f"{item['id']}: not free (status {item.get('status')}"
                         f"{', claimed ' + lc['text'] if lc else ''})")
    item.setdefault('claims', [])
    item['claims'] = list(item['claims'] or []) + [f'{stamp(when)} {session}']
    item['status'] = 'running'
    save(item)
    return item


def claim_curiosity_local(cid, session, root=HUNTS, when=None):
    os.makedirs(os.path.join(root, 'claims'), exist_ok=True)
    p = os.path.join(root, 'claims', cid + '.md')
    claims = []
    if os.path.exists(p):
        with open(p, encoding='utf-8') as fh:
            meta, _ = split(fh.read())
        claims = list(meta.get('claims') or [])
        if claims and not is_free({'status': 'running', 'claims': claims}, when) and not meta.get('released'):
            raise SystemExit(f'{cid}: already claimed ({claims[-1]})')
    claims.append(f'{stamp(when)} {session}')
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write(dump({'id': cid, 'claims': claims},
                      'A run claimed this curiosity (site/content/curiosities.yaml). Its follow-up sets the status there.\n'))
    return p


def curiosity_claims(root=HUNTS, now=None):
    """Curiosity ids with a live claim file (claims older than STALE_HOURS are free again)."""
    out = set()
    for p in glob.glob(os.path.join(root, 'claims', 'C-*.md')):
        with open(p, encoding='utf-8') as fh:
            meta, _ = split(fh.read())
        if not is_free({'status': 'running', 'claims': meta.get('claims') or []}, now):
            out.add(meta.get('id') or os.path.basename(p)[:-3])
    return out


def _git(*args, cwd=ROOT, check=True):
    r = subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f'git {" ".join(args)} failed: {r.stderr.strip()[:400]}')
    return r.stdout.strip()


def claim_pr(item_id, session, branch=None):
    """Claim through a small pull request from a scratch worktree of origin/main (the run's own checkout is untouched).
    Returns the PR number. Exit 4 if an older claim PR for the same id is already open (that run wins)."""
    _git('fetch', '-q', 'origin', 'main')
    tmp = tempfile.mkdtemp(prefix='claim-')
    _git('worktree', 'add', '-q', '--detach', tmp, 'origin/main')
    try:
        root = os.path.join(tmp, 'hunts')
        if item_id.startswith('C-'):
            claim_curiosity_local(item_id, session, root)
        else:
            claim_local(get(item_id, root), session)
        branch = branch or f'claude/claim-{item_id}-{utcnow().strftime("%Y%m%dT%H%M")}'
        _git('add', '-A', 'hunts', cwd=tmp)
        _git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m',
             f'chore: claim {item_id} for {session}', cwd=tmp)
        for wait in (0, 2, 4, 8, 16):
            if wait:
                import time
                time.sleep(wait)
            r = subprocess.run(['git', 'push', '-q', 'origin', f'HEAD:refs/heads/{branch}'], cwd=tmp,
                               capture_output=True, text=True)
            if r.returncode == 0:
                break
        else:
            raise SystemExit(f'push failed: {r.stderr.strip()[:300]}')
    finally:
        subprocess.run(['git', 'worktree', 'remove', '--force', tmp], cwd=ROOT, capture_output=True)
    body = (f'Claims `{item_id}` for {session} (tools/hunt_queue.py claim). Touches only `hunts/`; CI merges it.\n\n'
            '---\n_Generated by [Claude Code](https://claude.ai/code)_')
    out = subprocess.run(['gh', 'api', f'repos/{REPO}/pulls', '-f', f'title=claim: {item_id} ({session})',
                          '-f', f'head={branch}', '-f', 'base=main', '-f', f'body={body}'],
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f'opening the claim PR failed: {out.stderr.strip()[:300]}')
    mine = json.loads(out.stdout)['number']
    rivals = [n for n in open_claim_prs().get(item_id, []) if n < mine]
    if rivals:
        subprocess.run(['gh', 'api', '-X', 'PATCH', f'repos/{REPO}/pulls/{mine}', '-f', 'state=closed'],
                       capture_output=True, text=True)
        print(f'lost the race: claim PR #{min(rivals)} was first; closed #{mine}. Run `next` again.', file=sys.stderr)
        sys.exit(4)
    print(f'claimed {item_id}: PR #{mine} (branch {branch})')
    return mine


# ---------------------------------------------------------------- picking the next item
def hunch_blockers(text):
    return re.findall(r'after (H-\d{4,6})', text)


def pick(hour, root=HUNTS, curiosities=None, claimed_prs=None, now=None):
    """-> (id, reason). The slot is the run's start hour (UTC) modulo 4 (Derek, 6 Dec 2026: 2 / 1 / 1)."""
    now = now or utcnow()
    claimed_prs = claimed_prs or {}
    queue = sorted(load('queue', root), key=lambda q: (q.get('priority', 9999), q['id']))
    hunches = sorted(load('hunches', root), key=lambda h: (str(h.get('added', '')), h['id']))
    open_hunch_ids = {h['id'] for h in hunches if h.get('status') in ('open', 'running')}

    def free(it):
        return is_free(it, now) and it['id'] not in claimed_prs

    def runnable(q, slot):
        return (q.get('slot') == slot and q.get('who') == 'hourly' and not q.get('blocked_by') and free(q)
                and not any(b in open_hunch_ids for b in hunch_blockers(q.get('_body', '') + q.get('title', ''))))

    def first(slot):
        return next((q for q in queue if runnable(q, slot)), None)

    def small_hunch():
        return next((h for h in hunches if h.get('size') == 'small' and free(h)), None)

    slot = hour % 4
    tried = []
    if slot == 0:
        nasa = first('nasa-leftovers')
        if nasa and hour in (8, 20):
            return nasa['id'], 'slot 0 (follow-ups), NASA leftovers hour'
        # alternate: after a hunch test take a follow-up line, otherwise a hunch
        last = max([[(last_claim(h) or {}).get('time'), 'hunch'] for h in hunches if h.get('claims')]
                   + [[(last_claim(q) or {}).get('time'), 'follow-up'] for q in queue
                      if q.get('slot') == 'follow-up' and q.get('claims')],
                   key=lambda x: x[0] or dt.datetime.min.replace(tzinfo=dt.timezone.utc), default=[None, 'follow-up'])
        order = (['follow-up', 'hunch'] if last[1] == 'hunch' else ['hunch', 'follow-up'])
        for what in order:
            it = first('follow-up') if what == 'follow-up' else small_hunch()
            if it:
                return it['id'], f'slot 0 (follow-ups): {what} (last slot-0 claim was a {last[1]})'
            tried.append(what)
        fall = 'queue'
    elif slot == 1:
        taken = curiosity_claims(root, now) | set(claimed_prs)
        for c in (curiosities if curiosities is not None else _curiosities()):
            if c.get('status') == 'open' and c.get('size') == 'small' and c.get('id') not in taken:
                return c['id'], 'slot 1 (curiosities): oldest open small curiosity'
        tried.append('curiosity')
        fall = 'rerun'
    else:
        fall = 'rerun'
    if fall == 'rerun':
        it = first('rerun')
        if it:
            return it['id'], f'slot {slot}: re-run of old discards' + (f' (nothing in {tried})' if tried else '')
        tried.append('rerun')
    it = first('queue')
    if it:
        return it['id'], f'slot {slot}: first open Queue line (nothing free in {", ".join(tried) or "slot list"})'
    return None, f'slot {slot}: nothing free anywhere; invent a genuinely different search and add it with `new queue`'


def _curiosities():
    p = os.path.join(ROOT, 'site', 'content', 'curiosities.yaml')
    if not os.path.exists(p):
        return []
    with open(p, encoding='utf-8') as fh:
        return yaml.safe_load(fh) or []


# ---------------------------------------------------------------- finishing, adding
def finish(item_id, session, search, result, verdict=None, status='done', root=HUNTS, force=False):
    it = get(item_id, root)
    lc = last_claim(it)
    if not force and (it.get('status') != 'running' or not lc or lc['session'] != session):
        raise SystemExit(f'{item_id}: your claim is not on this copy (status {it.get("status")}, newest claim '
                         f'{lc["text"] if lc else "none"}). Run `git pull --rebase origin main` first; if the newest '
                         'claim is another session, that run took over: stop and open no PR (RUNBOOK section 0).')
    kind = kind_of(item_id)
    it['status'] = status
    if search:
        it['search'] = search if not it.get('search') else f"{it['search']}, {search}"
    if result:
        it['result'] = result
    it['finished'] = utcnow().strftime('%Y-%m-%d')
    if kind == 'hunches':
        if status == 'done' and verdict not in VERDICTS:
            raise SystemExit(f'a tested hunch needs --verdict, one of: {", ".join(VERDICTS)}')
        it['verdict'] = verdict or ''
        it['tested_in'] = search
        it['astrobot'] = 'pending'
    save(it)
    return it


def new_item(kind, fields, body, root=HUNTS):
    item_id = fields.pop('id', None) or next_id(kind, root)
    meta = {'id': item_id}
    meta.update({k: v for k, v in fields.items() if v is not None})
    meta.setdefault('status', 'open')
    meta.setdefault('added', utcnow().strftime('%Y-%m-%d'))
    if kind == 'queue':
        meta.setdefault('who', 'hourly')
        meta.setdefault('slot', 'queue')
        meta.setdefault('priority', max([q.get('priority', 0) for q in load('queue', root)] + [0]) + 10)
        meta.setdefault('blocked_by', '')
    if kind == 'findings':
        meta.setdefault('seen_in', [])
        meta['seen_count'] = len(meta['seen_in'])
    meta.setdefault('claims', [])
    p = os.path.join(root, kind, item_id + '.md')
    if os.path.exists(p):
        raise SystemExit(f'{item_id} already exists')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as fh:
        fh.write(dump(meta, body.rstrip('\n') + '\n'))
    return p


def seen(fid, search, note, root=HUNTS):
    it = get(fid, root)
    s = list(it.get('seen_in') or [])
    if search not in s:
        s.append(search)
    it['seen_in'], it['seen_count'] = s, len(s)
    it['_body'] = it['_body'].rstrip('\n') + f'\n- ({search}, {utcnow().strftime("%Y-%m-%d")}) {note}\n'
    save(it)
    return it


# ---------------------------------------------------------------- reports
def done_list(searches=os.path.join(ROOT, 'searches'), last=None):
    """One line per finished search, from its README: number, title, first bold result sentence."""
    rows = []
    for d in sorted(glob.glob(os.path.join(searches, 'TTS-[0-9][0-9][0-9][0-9]'))):
        p = os.path.join(d, 'README.md')
        if not os.path.exists(p):
            continue
        with open(p, encoding='utf-8') as fh:
            txt = fh.read(6000)
        m = re.search(r'^#\s+(.*)$', txt, re.M)
        title = re.sub(r'^TTS-\d{4}\s*[:.-]\s*', '', m.group(1).strip()) if m else ''
        b = re.search(r'\*\*(.+?)\*\*', txt, re.S)
        res = re.sub(r'\s+', ' ', b.group(1)).strip() if b else ''
        if res.lower().rstrip(':') in ('in plain words', 'result'):
            after = txt[b.end():b.end() + 400]
            res2 = re.search(r'\*\*(.+?)\*\*', after, re.S)
            res = re.sub(r'\s+', ' ', res2.group(1)).strip() if res2 else re.sub(r'\s+', ' ', after).strip()[:160]
        rows.append(f'- {os.path.basename(d)}: {title}' + (f'. {res}' if res else ''))
    return rows[-last:] if last else rows


def overview(root=HUNTS):
    """A short markdown page: the Queue in run order, open hunches, findings seen twice or more. The headings
    ("## Queue", "### Open hunches") are the ones Astrobot's What's-next page reads."""
    q = sorted(load('queue', root), key=lambda x: (x.get('priority', 9999), x['id']))
    out = ['# Hunt queue overview', '',
           'Generated by `python3 tools/hunt_queue.py overview` from hunts/ (do not edit by hand).', '',
           '## Re-runs on the new DIPLO']
    out += [f"- {x['id']} [{x['status']}] {x['title']}" for x in q if x.get('slot') == 'rerun' and x['status'] in ('open', 'running')]
    out += ['', '## Queue']
    for x in q:
        if x.get('slot') != 'rerun' and x.get('who') == 'hourly' and not x.get('blocked_by') and x['status'] in ('open', 'running'):
            out.append(f"- {x['id']} [{x['status']}{', ' + x['slot'] if x['slot'] != 'queue' else ''}] {x['title']}")
    out += ['', '## Waiting (blocked)']
    out += [f"- {x['id']} {x['title']} (blocked by: {x['blocked_by']})" for x in q
            if x.get('blocked_by') and x['status'] in ('open', 'running')]
    out += ['', '## Thread work']
    out += [f"- {x['id']} {x['title']}" for x in q if x.get('who') == 'thread' and x['status'] in ('open', 'running')]
    out += ['', '### Open hunches']
    for h in sorted(load('hunches', root), key=lambda x: (str(x.get('added', '')), x['id'])):
        if h['status'] in ('open', 'running'):
            text = re.sub(r'\s+', ' ', h['_body']).strip()
            out.append(f"- {h['id']} [{h['status']}, {h.get('size', '')}] {text}")
    out += ['', '## Findings seen in two or more searches (open)']
    for f in sorted(load('findings', root), key=lambda x: -int(x.get('seen_count') or 0)):
        if f['status'] == 'open' and int(f.get('seen_count') or 0) >= 2:
            out.append(f"- {f['id']} (seen {f['seen_count']}x) {f['title']}")
    return '\n'.join(out) + '\n'


def problems(root=HUNTS, now=None):
    bad, seen_ids = [], set()
    for kind in KINDS:
        try:
            items = load(kind, root)
        except (ValueError, yaml.YAMLError) as e:
            return [f'{kind}: {e}']
        for it in items:
            name = os.path.basename(it['_path'])[:-3]
            for k in REQUIRED[kind]:
                if it.get(k) in (None, ''):
                    bad.append(f'{name}: missing {k}')
            if it.get('id') != name or not re.fullmatch(ID_RE[kind], name):
                bad.append(f'{name}: id {it.get("id")!r} does not match the file name')
            if it.get('id') in seen_ids:
                bad.append(f'{name}: duplicate id')
            seen_ids.add(it.get('id'))
            if it.get('status') not in STATUSES[kind]:
                bad.append(f'{name}: status {it.get("status")!r} not one of {STATUSES[kind]}')
            if it.get('status') == 'running' and not last_claim(it):
                bad.append(f'{name}: running but no claims line')
            if kind == 'queue':
                if it.get('slot') not in SLOTS:
                    bad.append(f'{name}: slot {it.get("slot")!r} not one of {SLOTS}')
                if it.get('who') not in ('hourly', 'thread'):
                    bad.append(f'{name}: who must be hourly or thread')
                if not isinstance(it.get('priority'), int):
                    bad.append(f'{name}: priority must be a whole number')
            if kind == 'hunches':
                if it.get('size') not in ('small', 'large'):
                    bad.append(f'{name}: size must be small or large')
                body = it['_body']
                if it.get('status') in ('open', 'running') and ('TEST:' not in body or 'HELD UP IF' not in body):
                    bad.append(f'{name}: an open hunch needs both "TEST:" and "HELD UP IF:"')
                if it.get('status') == 'done':
                    if it.get('verdict') not in VERDICTS:
                        bad.append(f'{name}: a tested hunch needs verdict, one of {VERDICTS}')
                    if not re.fullmatch(r'TTS-\d{4}', str(it.get('tested_in') or '')):
                        bad.append(f'{name}: a tested hunch needs tested_in: TTS-NNNN')
            if kind == 'findings':
                s = it.get('seen_in') or []
                if not isinstance(s, list) or it.get('seen_count') != len(s):
                    bad.append(f'{name}: seen_count must equal the number of seen_in entries')
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    n = sub.add_parser('next')
    n.add_argument('--hour', type=int, default=None, help='UTC start hour (default: now)')
    n.add_argument('--offline', action='store_true', help='do not look for open claim PRs')
    c = sub.add_parser('claim')
    c.add_argument('id')
    c.add_argument('--session', required=True)
    c.add_argument('--pr', action='store_true', help='claim through a pull request (hourly runs)')
    c.add_argument('--branch')
    f = sub.add_parser('finish')
    f.add_argument('id')
    f.add_argument('--session', required=True)
    f.add_argument('--search', default='')
    f.add_argument('--result', default='')
    f.add_argument('--verdict')
    f.add_argument('--status', default='done', choices=['done', 'dropped', 'open'])
    f.add_argument('--force', action='store_true', help='a thread closing an item it did not claim')
    nw = sub.add_parser('new')
    nw.add_argument('kind', choices=['queue', 'hunch', 'finding'])
    nw.add_argument('--id')
    nw.add_argument('--title')
    nw.add_argument('--slot', choices=SLOTS)
    nw.add_argument('--who', choices=['hourly', 'thread'])
    nw.add_argument('--size', choices=['small', 'large'])
    nw.add_argument('--priority', type=int)
    nw.add_argument('--blocked-by')
    nw.add_argument('--raised-by', help='TTS-NNNN that raised it')
    nw.add_argument('--name', help='hunch: short name')
    nw.add_argument('--seen-in', nargs='*')
    nw.add_argument('--gate')
    nw.add_argument('--body', required=True, help='the text (a hunch: "HUNCH: ... TEST: ... HELD UP IF: ...")')
    s = sub.add_parser('seen')
    s.add_argument('id')
    s.add_argument('--search', required=True)
    s.add_argument('--note', required=True)
    ls = sub.add_parser('list')
    ls.add_argument('kind', nargs='?', default='queue', choices=list(KINDS))
    ls.add_argument('--all', action='store_true')
    d = sub.add_parser('done')
    d.add_argument('--last', type=int)
    sub.add_parser('overview')
    sub.add_parser('check')
    im = sub.add_parser('import-ledger', help='one-off: turn LEDGER.md into hunts/ files')
    im.add_argument('ledger')
    im.add_argument('--out', default=HUNTS)
    a = ap.parse_args(argv)

    if a.cmd == 'next':
        hour = utcnow().hour if a.hour is None else a.hour
        item, why = pick(hour, claimed_prs=open_claim_prs(a.offline))
        print(item or 'none')
        print(why, file=sys.stderr)
        if item and not item.startswith('C-'):
            print(os.path.relpath(path_of(item), ROOT), file=sys.stderr)
        return 0 if item else 3
    if a.cmd == 'claim':
        if a.pr:
            claim_pr(a.id, a.session, a.branch)
        elif a.id.startswith('C-'):
            print(claim_curiosity_local(a.id, a.session))
        else:
            claim_local(get(a.id), a.session)
            print(f'claimed {a.id} in this checkout (commit it in your PR)')
        return 0
    if a.cmd == 'finish':
        it = finish(a.id, a.session, a.search, a.result, a.verdict, a.status, force=a.force)
        print(f"{it['id']}: {it['status']}")
        return 0
    if a.cmd == 'new':
        kind = {'queue': 'queue', 'hunch': 'hunches', 'finding': 'findings'}[a.kind]
        fields = {'id': a.id, 'title': a.title, 'slot': a.slot, 'who': a.who, 'size': a.size,
                  'priority': a.priority, 'blocked_by': a.blocked_by, 'raised_by': a.raised_by, 'name': a.name,
                  'seen_in': a.seen_in, 'gate': a.gate}
        print(new_item(kind, fields, a.body))
        return 0
    if a.cmd == 'seen':
        it = seen(a.id, a.search, a.note)
        print(f"{it['id']}: seen {it['seen_count']}x" + ('  <- two or more: tell the coordinator in your closing message'
                                                         if it['seen_count'] >= 2 else ''))
        return 0
    if a.cmd == 'list':
        rows = load(a.kind)
        if a.kind == 'queue':
            rows.sort(key=lambda x: (x.get('priority', 9999), x['id']))
        for it in rows:
            if a.all or it.get('status') in ('open', 'running', 'fixing'):
                extra = it.get('title') or re.sub(r'\s+', ' ', it['_body']).strip()[:150]
                tag = it.get('slot') or it.get('size') or f"seen {it.get('seen_count')}x"
                blk = ' BLOCKED' if it.get('blocked_by') else ''
                print(f"{it['id']} [{it['status']}, {tag}{blk}] {extra}")
        return 0
    if a.cmd == 'done':
        print('\n'.join(done_list(last=a.last)))
        return 0
    if a.cmd == 'overview':
        sys.stdout.write(overview())
        return 0
    if a.cmd == 'check':
        bad = problems()
        for b in bad:
            print('PROBLEM:', b)
        counts = {k: len(load(k)) for k in KINDS}
        print(f"{counts['queue']} queue, {counts['hunches']} hunches, {counts['findings']} findings, {len(bad)} problems")
        return 1 if bad else 0
    if a.cmd == 'import-ledger':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from hunt_queue_import import import_ledger  # one-off, kept in its own file
        print(json.dumps(import_ledger(a.ledger, a.out), indent=1))
        return 0


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main())
