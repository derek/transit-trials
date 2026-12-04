"""Claude-written text for the search jobs, paid from the Claude Platform (API) credit, not the plan.

Two jobs, both with Haiku (claude-haiku-5-5, about $0.10 per million words in, $0.50 out):

  python3 tools/platform_llm.py ledger-review [--apply]   nightly review of the search ledger
  python3 tools/platform_llm.py writeup --kind intro|readme|closing --input FILE... [--out FILE]

The compute (searches, vetting) still runs where it runs. Only the writing moves here.

Key: environment variable ANTHROPIC_API_KEY, else the file named by PLATFORM_KEY_FILE, else
/mnt/project-files/.secrets/anthropic_api_key. Never print it, commit it or put it in a prompt.
Every call is logged (tokens only, no text) to /mnt/project-files/hourly-searches/platform_usage.jsonl.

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


def ask(system, user, purpose, max_tokens=8000):
    """One Haiku call. Returns the text. Raises on an API error (never counts an error as an answer)."""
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


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('ledger-review')
    r.add_argument('--apply', action='store_true', help='write the ledger (default: show the plan only)')
    w = sub.add_parser('writeup')
    w.add_argument('--kind', required=True, choices=sorted(KIND_RULES))
    w.add_argument('--input', nargs='+', required=True, help='files holding every fact and number to use')
    w.add_argument('--out')
    a = p.parse_args(argv)
    return cmd_ledger_review(a) if a.cmd == 'ledger-review' else cmd_writeup(a)


if __name__ == '__main__':
    sys.exit(main())
