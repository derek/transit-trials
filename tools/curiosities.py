"""Curiosities: odd non-planet things the hunts saw, logged and followed up one at a time.

Why (6 Dec 2026, the project lead): the hunts rule out many signals that are still interesting (an eclipsing pair no
list has, a dimming with an odd shape, a period that drifts) and used to drop them. Each now gets an entry in
site/content/curiosities.yaml, and about one hourly run in four takes the oldest open one and tries to explain it.
Runbook: ops/hourly/RUNBOOK.md sections 1 and 3d.

    python3 tools/curiosities.py list     # open curiosities, oldest first, minus ones a run has claimed
    python3 tools/curiosities.py next     # the next free id (C-NNNN)
    python3 tools/curiosities.py check    # exit 1 on a malformed entry, a banned word, or a follow-up README missing

A run claims one with `python3 tools/hunt_queue.py claim C-NNNN --session <id> --pr` (since 6 Dec 2026: a small pull request
adding hunts/claims/C-NNNN.md). Before that, a claim was a ledger "Done" line starting `CURIOSITY C-NNNN CLAIMED <UTC>`;
`--ledger PATH` still reads those.
The site build calls problems() too, so a bad entry stops the build.
"""
import argparse
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(ROOT, 'site', 'content', 'curiosities.yaml')
DEFAULT_LEDGER = '/mnt/project-files/hourly-searches/LEDGER.md'
STATUSES = ('open', 'already known', 'explained', 'still odd', 'inconclusive')
KINDS = ('eclipsing pair', 'pulsating star', 'spotted star', 'flare', 'odd dimming', 'period change', 'heartbeat',
         'unlisted variable', 'neighbour star', 'other')
REQUIRED = ('id', 'star', 'kind', 'noted', 'what', 'question', 'evidence', 'catalogues', 'size', 'status')
# Project wording rules (AGENTS.md): no claim words, no planet names.
BANNED = re.compile(r'\b(discover\w*|confirm\w*|validat\w*|new (?:planet|star|pair|variable)s?)\b|\b[A-Z]{2,}[- ]?\d+ ?b\b',
                    re.I)
TTS = re.compile(r'TTS-\d{4}')


def load(path=DEFAULT_FILE):
    with open(path, encoding='utf-8') as fh:
        data = yaml.safe_load(fh) or []
    if not isinstance(data, list):
        raise ValueError(f'{path}: must be a list of curiosities')
    return data


def _text(c):
    parts = [str(c.get(k, '')) for k in ('what', 'question', 'catalogues')]
    fu = c.get('followed_up') or {}
    if isinstance(fu, dict):
        parts.append(str(fu.get('outcome', '')))
    return ' '.join(parts)


def problems(items, root=ROOT):
    """One line per problem: missing fields, bad values, banned words, ids out of order, missing evidence."""
    bad, seen, last = [], set(), 0
    for i, c in enumerate(items):
        if not isinstance(c, dict):
            bad.append(f'entry {i + 1}: not a mapping')
            continue
        cid = c.get('id', f'entry {i + 1}')
        for k in REQUIRED:
            if c.get(k) in (None, ''):
                bad.append(f'{cid}: missing {k}')
        m = re.fullmatch(r'C-(\d{4})', str(c.get('id', '')))
        if not m:
            bad.append(f'{cid}: id must look like C-0001')
        else:
            n = int(m.group(1))
            if cid in seen:
                bad.append(f'{cid}: id used twice')
            if n <= last:
                bad.append(f'{cid}: ids must go up, oldest first')
            seen.add(cid)
            last = max(last, n)
        if c.get('kind') not in KINDS:
            bad.append(f'{cid}: kind "{c.get("kind")}" is not one of {", ".join(KINDS)}')
        if c.get('size') not in ('small', 'large'):
            bad.append(f'{cid}: size must be small or large')
        st = c.get('status')
        if st not in STATUSES:
            bad.append(f'{cid}: status "{st}" is not one of {", ".join(STATUSES)}')
        noted = c.get('noted') or {}
        if not (isinstance(noted, dict) and noted.get('date') and TTS.fullmatch(str(noted.get('search', '')))):
            bad.append(f'{cid}: noted needs a date and the search that saw it (TTS-NNNN)')
        ev = str(c.get('evidence', ''))
        if ev and not os.path.exists(os.path.join(root, ev)):
            bad.append(f'{cid}: evidence {ev} does not exist in the repo')
        fu = c.get('followed_up')
        if st and st != 'open':
            if not (isinstance(fu, dict) and fu.get('date') and TTS.fullmatch(str(fu.get('search', ''))) and fu.get('outcome')):
                bad.append(f'{cid}: status "{st}" needs followed_up with date, search (TTS-NNNN) and outcome')
        elif fu:
            bad.append(f'{cid}: an open curiosity has no followed_up yet (set the status too)')
        if st == 'still odd' and str(c.get('catalogues', '')).strip().lower().startswith('not checked'):
            bad.append(f'{cid}: "still odd" needs the catalogues checked first')
        w = BANNED.search(_text(c))
        if w:
            bad.append(f'{cid}: wording "{w.group(0)}" (say unlisted, candidate or signal; AGENTS.md)')
    return bad


def readme_problems(items, root=ROOT):
    """A follow-up search README that exists must have a '## Curiosity follow-up' section naming the id."""
    bad = []
    for c in items:
        fu = c.get('followed_up') if isinstance(c, dict) else None
        if not isinstance(fu, dict) or c.get('status') == 'open':
            continue
        if fu.get('search') == (c.get('noted') or {}).get('search') or str(fu.get('date', '')) < '2026-12-06':
            continue  # settled in the run that saw it, or before this rule existed
        path = os.path.join(root, 'searches', str(fu.get('search')), 'README.md')
        if not os.path.exists(path):
            bad.append(f'{c["id"]}: followed up in {fu.get("search")} but searches/{fu.get("search")}/README.md is missing')
            continue
        with open(path, encoding='utf-8') as fh:
            txt = fh.read()
        if not re.search(r'^## Curiosity follow-up\b', txt, re.M) or c['id'] not in txt:
            bad.append(f'{c["id"]}: searches/{fu.get("search")}/README.md has no "## Curiosity follow-up" section naming it')
    return bad


def claimed(ledger_text):
    """Ids a run has claimed in the ledger: a line starting "- CURIOSITY C-NNNN" (or "- CLAIMED <UTC> CURIOSITY C-NNNN")."""
    return set(re.findall(r'^-\s*(?:CLAIMED \S+\s+)?CURIOSITY (C-\d{4})', ledger_text, re.M))


def next_id(items):
    nums = [int(m.group(1)) for c in items if isinstance(c, dict) for m in [re.fullmatch(r'C-(\d{4})', str(c.get('id')))] if m]
    return f'C-{(max(nums) if nums else 0) + 1:04d}'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['list', 'next', 'check'])
    ap.add_argument('--file', default=DEFAULT_FILE)
    ap.add_argument('--ledger', default=None, help='also read claims from an old ledger file')
    a = ap.parse_args(argv)
    items = load(a.file)
    if a.cmd == 'next':
        print(next_id(items))
        return 0
    if a.cmd == 'list':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import hunt_queue
        taken = hunt_queue.curiosity_claims()
        if a.ledger is None and not os.path.isdir(os.path.join(ROOT, 'hunts', 'queue')):
            a.ledger = DEFAULT_LEDGER   # before the switch-over the claims were ledger lines
        if a.ledger:
            if os.path.exists(a.ledger):
                with open(a.ledger, encoding='utf-8') as fh:
                    taken |= claimed(fh.read())
            else:
                print(f'note: ledger not found at {a.ledger}; its claims not checked', file=sys.stderr)
        for c in items:
            if c.get('status') == 'open':
                tag = ' CLAIMED' if c['id'] in taken else ''
                print(f"{c['id']} [{c['size']}{tag}] {c['star']} ({c['kind']}, {c['noted']['search']}): {c['question']}")
        return 0
    bad = problems(items) + readme_problems(items)
    for b in bad:
        print('PROBLEM:', b)
    print(f'{len(items)} curiosities, {sum(1 for c in items if c.get("status") == "open")} open, {len(bad)} problems')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
