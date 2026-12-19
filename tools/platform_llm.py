"""Claude-written text for the search jobs, paid from the Claude Platform (API) credit, not the plan.

Two jobs, both with Haiku (claude-haiku-5-5, about $0.10 per million words in, $0.50 out):

  python3 tools/platform_llm.py queue-review [--apply [--pr]]   nightly review of the hunt queue (hunts/queue/)
  python3 tools/platform_llm.py ledger-review [--apply]   old name: since the ledger was retired (6 Dec 2026) it runs
                                                          queue-review and, with --apply, opens the PR itself
  python3 tools/platform_llm.py writeup --kind intro|readme|closing --input FILE... [--out FILE]

The compute (searches, vetting) still runs where it runs. Only the writing moves here.

Key: environment variable ANTHROPIC_API_KEY, else the file named by PLATFORM_KEY_FILE, else
/mnt/project-files/.secrets/anthropic_api_key. Never print it, commit it or put it in a prompt.
Every call is logged (tokens only, no text) to /mnt/project-files/hourly-searches/platform_usage.jsonl.

The queue review never lets the model rewrite an entry: it answers with moves (an id, Q or W, and the id it goes after),
and this script only changes that file's priority and blocked_by. Running, done and thread entries never move.
The old ledger review (below) worked the same way on lines of the one big file.
The ledger review never lets the model rewrite the file. The model answers with a short list of moves
(which line goes where); this script applies them, refuses anything that would drop, edit or move a
CLAIMED line, and checks that no line was lost before it writes (docs/PLATFORM_CREDIT.md).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time

MODEL = 'claude-haiku-5-5'
LEDGER = '/mnt/project-files/hourly-searches/LEDGER.md'
LOCK = '/mnt/project-files/hourly-searches/RUNNING'
USAGE_LOG = '/mnt/project-files/hourly-searches/platform_usage.jsonl'
KEY_FILE = '/mnt/project-files/.secrets/anthropic_api_key'

HOUSE_RULES = """You write for Derek's Transit Trials project. Derek is not an astronomer: plain words, short sentences,
no jargon without a one-line explanation. Open with the result in the first sentence.
Wording rules (strict): never say discovered, confirmed or validated; never call anything a planet; use
"candidate", "signal", "archival analysis", "vetting tests". Tiers are: Strong candidate, Vetted, Weak
candidate, Unconfirmed signal, Ruled out. No courtroom words. "Ruled out", not "rejected" or "acquitted".
Use only numbers that appear in the material you are given; never invent or round a number. If a number
is not in the material, say it was not measured. An outage, timeout or empty input is "unmeasured", never a pass."""

KIND_RULES = {
    'intro': "Write the short topic intro for a new search: three labelled parts, 'What it looks for', 'Why it is "
             "interesting', 'How it works' (what the cheap tests and the upside-down check do). Use \"we\". About 150 words.",
    'readme': "Write the plain-language README for the search folder: result first, then what was searched "
              "(stars searched), what survived each step with counts, what is unmeasured, and the files the numbers came from. "
              "End with a section 'Suggested test improvements' (rules below), or the single word 'none'. "
              "Suggested test improvements: list only weaknesses this run measured, each with the evidence as counts and the "
              "file, a 95% range for counts under about 200 trials, and how sure we are (clear, likely or hunch). Say what loosening "
              "would let through. Never suggest a change that only rescues this run's own signal. 'none' is a normal answer.",
    'closing': "Write the closing message for the thread: at most 80 words, result first, then anything that needs a decision, "
               "then the PR link if one is given. If nothing survived, say it is a clean negative.",
}

BANNED = re.compile(r'\b(discover(?:ed|y|ies)|confirmed|validated|acquitted|guilty|verdict of innocence)\b', re.I)


# ---------------------------------------------------------------- API plumbing
def load_key():
    key = os.environ.get('ANTHROPIC_API_KEY', '').strip()
    if not key:
        path = os.environ.get('PLATFORM_KEY_FILE', KEY_FILE)
        try:
            key = open(path).read().strip()
        except OSError:
            key = ''
    if not key:
        sys.exit('No API key: set ANTHROPIC_API_KEY or put it in %s (see docs/PLATFORM_CREDIT.md).' % KEY_FILE)
    return key


def api_enabled():
    """Kill switch (Derek, 19 Dec 2026): no Console-credit calls unless PLATFORM_LLM_ON=1 is set."""
    return os.environ.get('PLATFORM_LLM_ON', '').strip() == '1'


def ask(system, user, purpose, max_tokens=8000):
    """One Haiku call. Returns the text. Raises on an API error (never counts an error as an answer)."""
    if not api_enabled():
        sys.stderr.write('Platform credit is OFF (Derek, 19 Dec 2026): no API call made. Write the text yourself and say so '
                         'in the PR body, or set PLATFORM_LLM_ON=1 to turn it back on (docs/PLATFORM_CREDIT.md).\n')
        sys.exit(5)
    try:
        import anthropic
    except ImportError:
        sys.exit('Run: pip install anthropic')
    # Always the real API host: ANTHROPIC_BASE_URL in a session can point somewhere else.
    client = anthropic.Anthropic(api_key=load_key(), base_url='https://api.anthropic.com')
    r = client.messages.create(model=MODEL, max_tokens=max_tokens, system=system,
                               messages=[{'role': 'user', 'content': user}])
    _log_usage(purpose, r)
    if r.stop_reason in ('max_tokens', 'refusal'):
        raise RuntimeError('model stopped early: %s' % r.stop_reason)
    return ''.join(b.text for b in r.content if b.type == 'text')


def _log_usage(purpose, r):
    row = {'utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'purpose': purpose, 'model': MODEL,
           'input_tokens': r.usage.input_tokens, 'output_tokens': r.usage.output_tokens}
    try:
        with open(USAGE_LOG, 'a') as f:
            f.write(json.dumps(row) + '\n')
    except OSError:
        pass


# ---------------------------------------------------------------- number / wording check
def numbers_in(text):
    return set(re.findall(r'\d+(?:[.,]\d+)*', text))


def check_text(output, source_text):
    """Problems with a write-up: numbers not in the inputs, banned words. Empty list = fine."""
    probs = []
    src = numbers_in(source_text)
    for n in sorted(numbers_in(output) - src):
        if n not in ('0', '1', '2', '3', '95'):  # small counts like "three parts" and the 95% range are allowed
            probs.append('number not in the inputs: ' + n)
    for m in BANNED.finditer(output):
        probs.append('banned word: ' + m.group(0))
    return probs


def cmd_writeup(a):
    parts = []
    for p in a.input:
        parts.append('=== %s ===\n%s' % (os.path.basename(p), open(p).read()))
    material = '\n\n'.join(parts)
    out = ask(HOUSE_RULES, KIND_RULES[a.kind] + '\n\nMaterial (the only source of facts and numbers):\n\n' + material,
              'writeup-' + a.kind)
    probs = check_text(out, material)
    if a.out:
        open(a.out, 'w').write(out)
    else:
        print(out)
    if probs:
        print('CHECK FAILED, read before using:\n  ' + '\n  '.join(probs), file=sys.stderr)
        return 3
    return 0


# ---------------------------------------------------------------- ledger parsing
SECTIONS = {  # letter -> start-heading text (the item lines run until the next heading)
    'G': '### B, remaining work',
    'Q': '## Queue',
    'W': '## Waiting',
}


class Item:
    def __init__(self, text):
        self.text = text
        self.id = hashlib.sha1(text.encode()).hexdigest()[:6]

    @property
    def pinned(self):
        return 'CLAIMED' in self.text


def parse(lines):
    """-> {letter: (start, end, preamble_lines, [Item])}; item lines are bullets plus their continuation lines."""
    out = {}
    for letter, head in SECTIONS.items():
        start = next((i for i, l in enumerate(lines) if l.startswith(head)), None)
        if start is None:
            sys.exit('Ledger heading not found: ' + head)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith('#')), len(lines))
        pre, items, cur = [], [], None
        for l in lines[start + 1:end]:
            if l.startswith('- '):
                cur = [l]
                items.append(cur)
            elif cur is not None:
                cur.append(l)
            else:
                pre.append(l)
        built = []
        for it in items:
            while it and not it[-1].strip():
                it.pop()
            built.append(Item('\n'.join(it)))
        out[letter] = (start, end, pre, built)
    return out


def render(lines, parsed):
    """Rebuild the file from the parsed sections (back to front so line numbers stay valid)."""
    new = list(lines)
    for letter in sorted(parsed, key=lambda k: -parsed[k][0]):
        start, end, pre, items = parsed[letter]
        body = list(pre)
        for it in items:
            body.extend(it.text.split('\n'))
        body.append('')
        new[start + 1:end] = body
    return new


def apply_moves(parsed, moves, stamp):
    """Apply the model's moves. Returns (applied, skipped-with-reasons). Never edits text beyond one note prefix."""
    by_id = {it.id: (letter, it) for letter, (_, _, _, items) in parsed.items() for it in items}
    applied, skipped = [], []
    for m in moves:
        iid, to, after, why = m.get('id'), m.get('to'), m.get('after'), (m.get('why') or '').strip()
        if iid not in by_id:
            skipped.append((iid, 'no such line'))
            continue
        letter, it = by_id[iid]
        if it.pinned:
            skipped.append((iid, 'CLAIMED lines never move'))
            continue
        if to not in parsed:
            skipped.append((iid, 'bad section ' + str(to)))
            continue
        dest = parsed[to][3]
        if after not in ('TOP', 'END') and after not in {x.id for x in dest}:
            skipped.append((iid, 'bad position'))
            continue
        parsed[letter][3].remove(it)
        pos = 0 if after == 'TOP' else len(dest) if after == 'END' else [x.id for x in dest].index(after) + 1
        note = '(moved %s by nightly review%s) ' % (stamp, ': ' + why if why else '')
        it.text = '- ' + note + it.text[2:]
        dest.insert(pos, it)
        applied.append(iid)
    return applied, skipped


def strip_notes(text):
    return re.sub(r'^- \(moved [^)]*\) ', '- ', text)


def multiset(parsed):
    return sorted(strip_notes(it.text) for (_, _, _, items) in parsed.values() for it in items)


# ---------------------------------------------------------------- ledger review
REVIEW_RULES = """You review Derek's search ledger each night. You never rewrite it. You answer with JSON only.
Lines are listed as [id] text. Sections: G = Gaia focus remaining work, Q = Queue, W = Waiting (hourly runs skip W).
Check for: (a) blocked lines sitting in G or Q ahead of runnable ones (a pending fix, an outage that is still open):
move them to W; move W lines back to Q when their blocker has cleared (newest Done lines and Waiting text tell you);
(b) one theme overweighted at the top of G or Q: interleave so back-to-back runs hit different kinds of star, and push
down themes that came back negative several times unless the method changed; (c) duplicates: do not merge, only flag;
(d) lines the newest results made stale or more urgent: move or flag. Keep every line. Lines marked pinned cannot move.
Prefer few, well-justified moves; "no change" is a normal answer.
Reply with this JSON and nothing else:
{"moves":[{"id":"abc123","to":"G|Q|W","after":"<id of the line it goes after in that section, or TOP, or END>","why":"short plain reason"}],
 "flags":["duplicate or stale line worth a human look, with ids"],
 "log":"2-4 plain sentences for the review log: what moved and why, or 'no change'",
 "theme_count":"one line, e.g. 'Gaia B open 12 (triples 5, ...); Queue 13 (...); Waiting 5'",
 "needs_derek":"empty string, unless a theme should be dropped entirely, a duplicate cannot be merged safely, or the top Thread-work item is due and has no thread; then one plain sentence"}"""


def listing(parsed, letter, title):
    rows = ['%s (%s):' % (title, letter)]
    for it in parsed[letter][3]:
        rows.append('[%s]%s %s' % (it.id, ' (pinned)' if it.pinned else '', re.sub(r'\s+', ' ', it.text)[:650]))
    return '\n'.join(rows)


def section_text(lines, head, limit=9000):
    i = next((k for k, l in enumerate(lines) if l.startswith(head)), None)
    if i is None:
        return ''
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith('## ')), len(lines))
    txt = '\n'.join(lines[i:j])
    return txt[-limit:] if len(txt) > limit else txt


def wait_for_lock(minutes=40):
    deadline = time.time() + minutes * 60
    while os.path.exists(LOCK):
        try:
            age = time.time() - os.path.getmtime(LOCK)
        except OSError:
            break
        if age > 100 * 60:
            print('Stale RUNNING lock (older than 100 minutes): ignoring it.')
            break
        if time.time() > deadline:
            sys.exit(4)
        time.sleep(120)


def parse_json(text):
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*|\s*```$', '', text)
    return json.loads(text)


def cmd_ledger_review(a):
    if a.apply:
        wait_for_lock()
    lines = open(LEDGER).read().split('\n')
    parsed = parse(lines)
    now = dt.datetime.now(dt.timezone.utc)
    stamp = now.strftime('%-d %b %H:%MZ')
    material = '\n\n'.join([
        listing(parsed, 'G', 'Gaia focus, remaining work, in run order'),
        listing(parsed, 'Q', 'Queue, in run order'),
        listing(parsed, 'W', 'Waiting'),
        'THREAD WORK (read only):\n' + section_text(lines, '## Thread work', 6000),
        'NEWEST DONE LINES:\n' + section_text(lines, '## Done', 9000)[-9000:],
        'LAST REVIEW LOG ENTRIES:\n' + section_text(lines, '## Ledger review log', 5000),
    ])
    reply = ask(HOUSE_RULES + '\n\n' + REVIEW_RULES, material, 'ledger-review')
    try:
        plan = parse_json(reply)
    except ValueError:
        print('Model reply was not JSON; ledger left alone.\n' + reply[:500], file=sys.stderr)
        return 2
    print(json.dumps(plan, indent=1))
    if not a.apply:
        print('(dry run: nothing written; add --apply)')
        return 0

    # Re-read right before writing: other runs write the ledger too (last write wins).
    lines = open(LEDGER).read().split('\n')
    parsed = parse(lines)
    before = multiset(parsed)
    applied, skipped = apply_moves(parsed, plan.get('moves', []), stamp)
    if multiset(parsed) != before:
        print('Safety check failed: lines would be lost or changed. Ledger left alone.', file=sys.stderr)
        return 2
    new = render(lines, parsed)
    log_head = '## Ledger review log'
    entry = '- %s (nightly review, Haiku on Platform credit): %s Theme count: %s' % (
        now.strftime('%Y-%m-%d %H:%MZ'), (plan.get('log') or 'no change').strip(),
        (plan.get('theme_count') or 'not given').strip())
    if skipped:
        entry += ' Not applied: ' + '; '.join('%s (%s)' % s for s in skipped) + '.'
    if plan.get('flags'):
        entry += ' Flagged for a human: ' + ' | '.join(plan['flags']) + '.'
    while new and not new[-1].strip():
        new.pop()
    if not any(l.startswith(log_head) for l in new):
        sys.exit('Review log heading missing.')
    new += [entry, '']
    backup_dir = os.path.join(os.path.dirname(LEDGER), 'backups')
    os.makedirs(backup_dir, exist_ok=True)
    open(os.path.join(backup_dir, 'LEDGER-%s.md' % now.strftime('%Y%m%dT%H%MZ')), 'w').write('\n'.join(lines))
    for old in sorted(os.listdir(backup_dir))[:-14]:
        os.remove(os.path.join(backup_dir, old))
    open(LEDGER, 'w').write('\n'.join(new))
    time.sleep(10)
    if entry not in open(LEDGER).read():
        print('Edits did not survive (another run wrote the ledger). Run again.', file=sys.stderr)
        return 5
    print('Applied %d move(s); log entry written.' % len(applied))
    if plan.get('needs_derek'):
        print('NEEDS DEREK: ' + plan['needs_derek'])
    return 0


# ---------------------------------------------------------------- hunt queue review (since 6 Dec 2026)
QUEUE_REVIEW_RULES = """You review Derek's hunt queue each night. You never rewrite an entry. You answer with JSON only.
Each entry is one file in hunts/queue/, listed as [id] text, in run order. Q = runnable by hourly runs; W = blocked
(blocked_by is set, hourly runs skip it). Thread items and running items are listed for context and cannot move.
Check for: (a) blocked work sitting in Q ahead of runnable work (a pending fix, an outage still open): move it to W;
move W items back to Q when their blocker has cleared (the newest finished searches tell you); (b) one theme
overweighted at the top of Q: interleave so back-to-back runs hit different kinds of star, and push down themes that came
back negative several times unless the method changed; (c) duplicates: do not merge, only flag; (d) entries the newest
results made stale or more urgent: move or flag; (e) findings seen in two or more searches that have no fix yet: flag
them for the coordinator. Prefer few, well-justified moves; "no change" is a normal answer.
Reply with this JSON and nothing else:
{"moves":[{"id":"Q-0042","to":"Q|W","after":"<id it goes after in that list, or TOP, or END>","why":"short plain reason"}],
 "flags":["duplicate, stale or ready-to-fix entry worth a human look, with ids"],
 "log":"2-4 plain sentences for the review log: what moved and why, or 'no change'",
 "theme_count":"one line, e.g. 'Queue 13 (triples 5, ...); re-runs 6; Waiting 5'",
 "needs_derek":"empty string, unless a theme should be dropped entirely, a duplicate cannot be merged safely, or the top Thread-work item is due and has no thread; then one plain sentence"}"""


def queue_material(hq, root):
    q = sorted(hq.load('queue', root), key=lambda x: (x.get('priority', 9999), x['id']))
    live = [x for x in q if x['status'] in ('open', 'running')]
    rows = []
    for label, test in (('Q (runnable, run order)', lambda x: x['who'] == 'hourly' and not x.get('blocked_by')),
                        ('W (blocked)', lambda x: x['who'] == 'hourly' and x.get('blocked_by')),
                        ('Thread work (read only)', lambda x: x['who'] == 'thread')):
        rows.append(label + ':')
        for x in live:
            if test(x):
                tag = ' (running, cannot move)' if x['status'] == 'running' else ''
                blk = f" [blocked by: {x['blocked_by']}]" if x.get('blocked_by') else ''
                rows.append(f"[{x['id']}]{tag} ({x['slot']}){blk} {x['title']}: "
                            + re.sub(r'\s+', ' ', x['_body'])[:500])
        rows.append('')
    f = [x for x in hq.load('findings', root) if x['status'] == 'open' and int(x.get('seen_count') or 0) >= 2]
    rows.append('FINDINGS SEEN TWICE OR MORE (open):')
    rows += [f"[{x['id']}] seen {x['seen_count']}x in {', '.join(map(str, x['seen_in']))}: {x['title']}" for x in f]
    rows += ['', 'NEWEST FINISHED SEARCHES:'] + hq.done_list(last=15)
    log = os.path.join(root, 'REVIEW_LOG.md')
    if os.path.exists(log):
        rows += ['', 'LAST REVIEW LOG ENTRIES:', open(log, encoding='utf-8').read()[-3000:]]
    return '\n'.join(rows), q


def apply_queue_moves(hq, q, moves, stamp):
    """Move = change priority (and blocked_by for Q <-> W). Running, done and thread items never move."""
    live = {x['id']: x for x in q if x['status'] == 'open' and x['who'] == 'hourly'}
    applied, skipped = [], []

    def gap(it, to, after):
        dest = [x for x in sorted(live.values(), key=lambda x: (x['priority'], x['id']))
                if x is not it and bool(x.get('blocked_by')) == (to == 'W')]
        if after == 'TOP':
            return (dest[0]['priority'] - 10, dest[0]['priority']) if dest else (0, 10)
        if after == 'END':
            return (dest[-1]['priority'], dest[-1]['priority'] + 10) if dest else (0, 10)
        ids = [x['id'] for x in dest]
        if after not in ids:
            return None
        k = ids.index(after)
        return dest[k]['priority'], (dest[k + 1]['priority'] if k + 1 < len(dest) else dest[k]['priority'] + 10)

    for m in moves:
        iid, to, after, why = m.get('id'), m.get('to'), m.get('after'), (m.get('why') or '').strip()
        if iid not in live:
            skipped.append((iid, 'not an open hourly item'))
            continue
        if to not in ('Q', 'W'):
            skipped.append((iid, 'bad list ' + str(to)))
            continue
        it = live[iid]
        old_block = it.get('blocked_by', '')
        it['blocked_by'] = (f'(nightly review {stamp}) {why or "blocked"}' if to == 'W' else '')
        g = gap(it, to, after)
        if g is None:
            it['blocked_by'] = old_block
            skipped.append((iid, 'bad position'))
            continue
        if g[1] - g[0] < 2:     # no room between neighbours: space the whole queue out again in tens
            for n, x in enumerate(sorted(q, key=lambda x: (x.get('priority', 9999), x['id'])), 1):
                x['priority'] = n * 10
                hq.save(x)
            g = gap(it, to, after)
        it['priority'] = (g[0] + g[1]) // 2
        it['moved'] = f'{stamp} by nightly review' + (f': {why}' if why else '')
        hq.save(it)
        applied.append(iid)
    return applied, skipped


def cmd_queue_review(a):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import hunt_queue as hq
    root = hq.HUNTS
    material, q = queue_material(hq, root)
    now = dt.datetime.now(dt.timezone.utc)
    stamp = now.strftime('%-d %b %H:%MZ')
    stale = [x['id'] for x in q if x['status'] == 'running' and hq.is_free(x, now)]
    reply = ask(HOUSE_RULES + '\n\n' + QUEUE_REVIEW_RULES, material, 'queue-review')
    try:
        plan = parse_json(reply)
    except ValueError:
        print('Model reply was not JSON; queue left alone.\n' + reply[:500], file=sys.stderr)
        return 2
    print(json.dumps(plan, indent=1))
    if not a.apply:
        print('(dry run: nothing written; add --apply)')
        return 0
    applied, skipped = apply_queue_moves(hq, q, plan.get('moves', []), stamp)
    entry = '- %s (nightly review, Haiku on Platform credit): %s Theme count: %s' % (
        now.strftime('%Y-%m-%d %H:%MZ'), (plan.get('log') or 'no change').strip(),
        (plan.get('theme_count') or 'not given').strip())
    if skipped:
        entry += ' Not applied: ' + '; '.join('%s (%s)' % s for s in skipped) + '.'
    flags = list(plan.get('flags') or []) + ([f'stale claims (running over {hq.STALE_HOURS} h): {", ".join(stale)}']
                                             if stale else [])
    if flags:
        entry += ' Flagged for a human: ' + ' | '.join(flags) + '.'
    log = os.path.join(root, 'REVIEW_LOG.md')
    if not os.path.exists(log):
        open(log, 'w').write('# Hunt queue review log\n\nNewest last. The nightly review (tools/platform_llm.py '
                             'queue-review) appends one entry. The older log is in hunts/archive/.\n\n')
    with open(log, 'a', encoding='utf-8') as fh:
        fh.write(entry + '\n')
    print('Applied %d move(s); log entry written to hunts/REVIEW_LOG.md.' % len(applied))
    if a.pr:
        rc = open_review_pr(now, entry)
        if rc:
            return rc
    if plan.get('needs_derek'):
        print('NEEDS DEREK: ' + plan['needs_derek'])
    return 0


def open_review_pr(now, entry):
    """Commit hunts/ on a new branch and open a pull request; CI merges it (touches only hunts/)."""
    import subprocess
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    branch = 'claude/queue-review-' + now.strftime('%Y%m%dT%H%M')

    def git(*args):
        r = subprocess.run(['git', *args], cwd=root, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit('git %s failed: %s' % (' '.join(args), r.stderr.strip()[:300]))
        return r.stdout
    git('checkout', '-q', '-B', branch)
    git('add', 'hunts')
    git('-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m',
        'chore: nightly hunt queue review ' + now.strftime('%Y-%m-%d'))
    for wait in (0, 2, 4, 8):
        time.sleep(wait)
        if subprocess.run(['git', 'push', '-q', '-u', 'origin', branch], cwd=root).returncode == 0:
            break
    else:
        print('push failed', file=sys.stderr)
        return 5
    body = ('Nightly review of hunts/queue (tools/platform_llm.py queue-review). Touches only `hunts/`.\n\n'
            + entry + '\n\n---\n_Generated by Claude Code_')
    r = subprocess.run(['gh', 'api', 'repos/derek/transit-trials/pulls', '-f',
                        'title=chore: nightly hunt queue review ' + now.strftime('%Y-%m-%d'),
                        '-f', 'head=' + branch, '-f', 'base=main', '-f', 'body=' + body],
                       capture_output=True, text=True)
    if r.returncode:
        print('opening the PR failed: ' + r.stderr[:300], file=sys.stderr)
        return 5
    print('PR opened: #%s' % json.loads(r.stdout)['number'])
    return 0


def ledger_retired():
    try:
        with open(LEDGER, encoding='utf-8') as fh:
            return 'Hourly search ledger: RETIRED' in fh.read(2000)
    except OSError:
        return True


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('ledger-review')
    r.add_argument('--apply', action='store_true', help='write the ledger (default: show the plan only)')
    qr = sub.add_parser('queue-review', help='nightly review of hunts/queue (replaces ledger-review, 6 Dec 2026)')
    qr.add_argument('--apply', action='store_true', help='write the files (default: show the plan only)')
    qr.add_argument('--pr', action='store_true', help='then commit hunts/ on a new branch and open a PR')
    w = sub.add_parser('writeup')
    w.add_argument('--kind', required=True, choices=sorted(KIND_RULES))
    w.add_argument('--input', nargs='+', required=True, help='files holding every fact and number to use')
    w.add_argument('--out')
    a = p.parse_args(argv)
    if a.cmd == 'ledger-review' and ledger_retired():
        # the old nightly task text still says ledger-review: review hunts/ instead and land it through a PR
        print('The ledger is retired (hunts/ replaced it on 6 Dec 2026): running queue-review instead.')
        a.pr = a.apply
        return cmd_queue_review(a)
    if a.cmd == 'queue-review':
        return cmd_queue_review(a)
    return cmd_ledger_review(a) if a.cmd == 'ledger-review' else cmd_writeup(a)


if __name__ == '__main__':
    sys.exit(main())
