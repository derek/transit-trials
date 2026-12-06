"""Hunch leads: every hunt's "Hunch" becomes a ledger line, and a later hunt records whether it held up.

Why: a hunch written in a search README used to go nowhere (only the Astrobot feed read it). Since 5 Dec 2026
each real hunch gets one line under "Hunch leads" in the hourly ledger, with the test to run and what result
would count as "held up" (written BEFORE the test, so the answer can't be tuned afterwards). Runbook:
ops/hourly/RUNBOOK.md section 3c.

    python3 tools/hunch_leads.py list      # open leads, oldest first
    python3 tools/hunch_leads.py check     # exit 1 if a README hunch has no lead, or a line is malformed

Ledger line formats (one line each, in the "Hunch leads" section of LEDGER.md):
    - H-0182 [open, small] (TTS-0182, Metronome tilt) HUNCH: ... TEST: ... HELD UP IF: ... (added 2026-12-05)
    - H-0182 [held up] tested in TTS-0190 (2026-12-07): numbers ... Astrobot: pending
A lead that no TTS run raised (for example the Gaia DR4 scouting of 5 Dec 2026) takes a 6-digit id,\nscouting number + 3 digits (H-184001), so it never collides with a 4-digit TTS number.
Status after the id is "open, small|large" or one of: held up, did not hold up, inconclusive.
An unmeasured test is "inconclusive", never "held up"; when in doubt it is not "held up".
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LEDGER = '/mnt/project-files/hourly-searches/LEDGER.md'
SETTLED = ('held up', 'did not hold up', 'inconclusive')
LINE = re.compile(r'^- (H-\d{4,6}(?:\s*/\s*(?:H-)?\d{4,6})*)\s*\[([^\]]+)\](.*)$')


def parse_ledger(text):
    """Return one dict per hunch line: ids (list of 4-digit strings), status, size, settled, rest, line."""
    out = []
    for raw in text.splitlines():
        m = LINE.match(raw)
        if not m:
            continue
        ids = re.findall(r'(\d{4,6})', m.group(1))
        parts = [p.strip().lower() for p in m.group(2).split(',')]
        status = parts[0]
        out.append({'ids': ids, 'status': status, 'size': parts[1] if len(parts) > 1 else '',
                    'settled': status in SETTLED, 'rest': m.group(3), 'line': raw})
    return out


def line_problems(leads):
    """Malformed lines: an open lead needs its test and its pass condition; a settled one says where it was tested."""
    bad = []
    for ld in leads:
        tag = 'H-' + '/'.join(ld['ids'])
        if ld['settled']:
            if not re.search(r'tested in TTS-\d{4}', ld['rest']):
                bad.append(f'{tag}: settled line must say "tested in TTS-NNNN"')
        elif ld['status'] == 'open':
            if 'TEST:' not in ld['rest'] or 'HELD UP IF:' not in ld['rest']:
                bad.append(f'{tag}: open lead needs both "TEST:" and "HELD UP IF:"')
            if ld['size'] not in ('small', 'large'):
                bad.append(f'{tag}: open lead needs a size, "open, small" or "open, large"')
        else:
            bad.append(f'{tag}: unknown status [{ld["status"]}]')
    return bad


def hunch_section(readme_text):
    """The text of the README's "## Hunch" section, or None when there is none."""
    m = re.search(r'^## Hunch(?!\s+follow)\b[^\n]*\n(.*?)(?=^## |\Z)', readme_text, re.S | re.M)
    return m.group(1).strip() if m else None


def has_real_hunch(section):
    if section is None:
        return False
    return not re.match(r'(?i)^(hunch:?\s*)?none\b', section)


def readme_problems(leads, searches_dir, since):
    """READMEs with a real hunch but no lead; settled leads whose test README has no "Hunch follow-up"."""
    bad = []
    covered = {i for ld in leads for i in ld['ids']}
    for name in sorted(os.listdir(searches_dir)):
        m = re.fullmatch(r'TTS-(\d{4})', name)
        path = os.path.join(searches_dir, name, 'README.md')
        if not m or int(m.group(1)) < since or not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as f:
            sec = hunch_section(f.read())
        if has_real_hunch(sec) and m.group(1) not in covered:
            bad.append(f'{name}: README has a hunch but the ledger has no H-{m.group(1)} line')
    for ld in leads:
        if not ld['settled']:
            continue
        t = re.search(r'tested in (TTS-\d{4})', ld['rest'])
        path = os.path.join(searches_dir, t.group(1), 'README.md') if t else None
        if not path or not os.path.exists(path):
            continue  # the PR with that README may not be merged yet; not a failure here
        with open(path, encoding='utf-8') as f:
            txt = f.read()
        if not re.search(r'^## Hunch follow-up\b', txt, re.M) or not all(('H-' + i) in txt for i in ld['ids'][:1]):
            bad.append(f'{t.group(1)}: ledger says it tested H-{ld["ids"][0]} but its README has no '
                       f'"## Hunch follow-up" section naming it')
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cmd', choices=['list', 'check'])
    ap.add_argument('--ledger', default=DEFAULT_LEDGER)
    ap.add_argument('--searches', default=os.path.join(ROOT, 'searches'))
    ap.add_argument('--since', type=int, default=166, help='first TTS number the rule applies to')
    a = ap.parse_args(argv)
    if not os.path.exists(a.ledger):
        print(f'unmeasured: ledger not found at {a.ledger}', file=sys.stderr)
        return 2
    with open(a.ledger, encoding='utf-8') as f:
        leads = parse_ledger(f.read())
    if a.cmd == 'list':
        for ld in leads:
            if ld['status'] == 'open':
                print(f"H-{'/'.join(ld['ids'])} [{ld['size']}] {ld['rest'].strip()[:160]}")
        return 0
    bad = line_problems(leads) + readme_problems(leads, a.searches, a.since)
    for b in bad:
        print('PROBLEM:', b)
    print(f'{len(leads)} hunch lines, {sum(1 for l in leads if l["status"] == "open")} open, {len(bad)} problems')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
