"""One-off: turn the old hourly ledger (LEDGER.md) into hunts/ files (tools/hunt_queue.py), keeping every entry.

Run once at the switch-over (6 Dec 2026):  python3 tools/hunt_queue.py import-ledger /mnt/project-files/hourly-searches/LEDGER.md

What goes where:
- every line of "Re-runs on the new DIPLO", "Queue", "Thread work", "Waiting" and the Gaia focus lists -> hunts/queue/Q-NNNN.md,
  in the old run order (priority), with its status read off the line (DONE, CLAIMED, SPLIT, MOVED ...);
- every hunch line (open or settled) -> hunts/hunches/H-NNNN.md;
- the "Findings for the regression-gate baseline scorecard" lines -> hunts/findings/F-NNNN.md, grouped by the weakness they
  describe (rules below), with seen_in = the searches that reported it;
- the whole file, Done list and review log included, is kept unchanged in hunts/archive/LEDGER-<date>.md.
Each new file keeps the old text word for word in its body. Nothing is summarised away.
"""
import datetime as dt
import os
import re
import shutil

import hunt_queue as hq

SECTION_QUEUE = [  # (heading prefix, section label, default who, default slot) in old run order
    ('## Re-runs on the new DIPLO', 'Re-runs on the new DIPLO', 'hourly', 'rerun'),
    ('## Queue', 'Queue', 'hourly', 'queue'),
    ('### B, remaining work', 'Gaia focus B (remaining work)', 'hourly', 'queue'),
    ('### B. Right after release', 'Gaia focus B', 'hourly', 'queue'),
    ('### A. Before 2 Dec', 'Gaia focus A', 'hourly', 'queue'),
    ('## Waiting', 'Waiting', 'hourly', 'queue'),
    ('## Thread work', 'Thread work', 'thread', 'queue'),
]
ITEM = re.compile(r'^(- |\d+\. )')
FOLLOW_UP = re.compile(r'Follow-up on|follow-up on|deep follow-up|Closer look|Deep tests on|which-star check', re.I)

FINDING_RULES = [  # (regex on the line, title, gate) first match wins
    (r'triage rule', 'Helper triage rule of the Gaia edge-on hunts (TTS-0165 script) misses odd/even and drops real '
                     'eclipses on its upside-down condition', 'helper script'),
    (r'HW Vir|known-system step', 'Hot-subdwarf known-system step missed published HW Vir catalogues', 'search script'),
    (r'repeating eclipse', "Repeating-eclipse rule and the 0.5-day search floor", 'search'),
    (r'[Rr]estless|young spotty', 'Restless (spotty, young) stars hide small dips', 'search'),
    (r'NASA[- ]leftovers|nasa_leftovers', 'NASA leftovers: planted fakes rarely recovered, screen picks eclipsing pairs',
     'selection'),
    (r'mark_duplicates|candidate_rows|upside-down copies count', 'Copies of one signal and how they count (dup_of, '
                                                                  'null cutoff)', 'pipeline'),
    (r'periodic\.prep drops|without gates\.load', 'Deep eclipses clipped by the 20x-scatter cleaning', 'periodic.prep'),
    (r'leo_vetter|_check_cap|CI hang|OOM|vd\.explain|read_csv|DET_FLUX|column-name adapter',
     'Environment and tooling problems that leave tests unmeasured (not a gate weakness)', 'environment'),
    (r'(?i)single[- ]dip|single_transit|short-dip cutoff', 'Single-dip gates: cutoffs and checks that cost small planets',
     'single_transit_gates'),
    (r'G1_rot|x Prot|whole multiples', 'Spin test G1_rot: echoes at whole multiples of the spin, and real pairs '
                                       'rejected', 'G1_rot'),
    (r'G1_oot|flatness', 'Flatness test G1_oot rejects real long or shallow transits', 'G1_oot'),
    (r'pulsat|smooth-wave|large-amplitude|pre-whitening', 'Pulsating stars set the cutoffs and hide dips', 'cutoffs'),
    (r'G3_size', 'Size gate G3 makes the search blind to giant planets and brown dwarfs', 'G3_size'),
    (r'TESScut|aperture|pixels\.run|pixel\.host', 'Own photometry and the pixel step (aperture, host, cutouts)', 'pixel'),
    (r'density_match', 'Density test uses a star size with dust ignored', 'stellar.density_match'),
    (r'neighbour', 'Odd/even check fooled by a variable neighbour', 'odd/even'),
    (r'cross-match', 'Catalogue cross-match on period only', 'helper script'),
    (r'pair-ratio|doubly eclipsing', 'Doubly eclipsing search: pair-ratio window and wrong catalogue periods', 'search'),
    (r'USP|half period', 'Ultra-short periods missed', 'search'),
]


def sections(lines):
    """{heading line index: heading}"""
    return {i: l for i, l in enumerate(lines) if l.startswith('#')}


def block(lines, head_prefix):
    """Lines of the section that starts with head_prefix, up to the next heading of the same or higher level."""
    start = next((i for i, l in enumerate(lines) if l.startswith(head_prefix)), None)
    if start is None:
        return []
    level = len(head_prefix) - len(head_prefix.lstrip('#'))
    end = len(lines)
    for j in range(start + 1, len(lines)):
        m = re.match(r'^(#+) ', lines[j])
        if m and len(m.group(1)) <= level:
            end = j
            break
    return lines[start + 1:end]


def items(blines):
    out, cur = [], None
    for l in blines:
        if ITEM.match(l):
            cur = [l]
            out.append(cur)
        elif cur is not None and l.strip():
            cur.append(l)
        elif cur is not None and not l.strip():
            cur = None
    return ['\n'.join(x).rstrip() for x in out]


def strip_label(text):
    t = re.sub(r'^(- |\d+\. )', '', text)
    t = re.sub(r'^[A-Z]\d+[a-z]?\. ', '', t)      # "B15b. "
    return t


def lead_status(text, now):
    t = strip_label(text)
    core = re.sub(r'^(\([^)]*\)\s*)+', '', t)    # leading "(moved ...)" notes
    for s in (t, core):
        if re.match(r'^(PART \d+ |SLICE \d+ |REMAINDER )?DONE\b|^DIAGNOSED\b|^PARTIAL\b', s):
            return 'done', None
        if re.match(r'^(SPLIT|MOVED)\b', s):
            return 'dropped', None
        m = re.match(r'^(?:RE-)?CLAIMED (\d{4}-\d\d-\d\dT\d\d:\d\dZ)\s*(?:\(([^)]*)\)|by ([^(;.]*))?', s)
        if m:
            when = dt.datetime.strptime(m.group(1), '%Y-%m-%dT%H:%MZ').replace(tzinfo=dt.timezone.utc)
            who = (m.group(2) or m.group(3) or 'unknown').strip()
            sess = re.search(r'session_\w+', who)
            claim = f'{m.group(1)} {sess.group(0) if sess else re.sub(r"[^A-Za-z0-9_-]+", "-", who)[:40]}'
            return ('running' if now - when < dt.timedelta(hours=hq.STALE_HOURS) else 'done'), claim
    return 'open', None


def title_of(text):
    t = strip_label(text).split('\n')[0]
    tag = re.search(r'\[(?:hourly|thread|testing-flow)[^\]]*\]\s*(?:\([^)]*\)\s*)*(.{12,})', t)
    if re.match(r'^(?:(?:PART \d+ |SLICE \d+ |REMAINDER )?DONE|DIAGNOSED|PARTIAL|SPLIT|MOVED|(?:RE-)?CLAIMED)\b', t) and tag:
        t = tag.group(1)
    t = re.sub(r'^(?:(?:PART \d+ |SLICE \d+ )?DONE|DIAGNOSED|PARTIAL|SPLIT|MOVED|(?:RE-)?CLAIMED)\b[^.]*?(\([^)]*\))?[^.]*?\.\s*', '', t)
    for _ in range(4):
        t = re.sub(r'^\s*(\([^()]*(\([^()]*\)[^()]*)*\)|\[[^\]]*\])\s*', '', t)
    t = re.sub(r'^(WAS:|Was:)\s*', '', t).strip()
    t = re.split(r'(?<=[a-z0-9)])[.:;] ', t, maxsplit=1)[0]
    t = re.sub(r'\s+', ' ', t).strip(' .')
    return (t[:117] + '...') if len(t) > 120 else (t or strip_label(text)[:100])


def first_date(text, default):
    m = re.search(r'added (\d{4}-\d\d-\d\d)', text) or re.search(r'(20\d\d-\d\d-\d\d)', text)
    return m.group(1) if m else default


def import_queue(lines, out, now, today):
    rows, pri, seen_text = [], 0, set()
    for head, label, who, slot in SECTION_QUEUE:
        for text in items(block(lines, head)):
            if text in seen_text:
                continue
            seen_text.add(text)
            pri += 10
            status, claim = lead_status(text, now)
            w = 'thread' if (who == 'thread' or re.search(r'\[(thread|testing-flow)|own thread|NOT for hourly', text)) \
                else 'hourly'
            s = slot
            if label == 'Waiting' and re.search(r'NASA LEFTOVERS', text):
                s = 'nasa-leftovers'
            elif slot == 'queue' and FOLLOW_UP.search(text):
                s = 'follow-up'
            blocked = ''
            if label == 'Waiting' and status == 'open':
                m = re.search(r'(WAITING for [^.;(]*|BLOCKED: [^.;]*|AFTER [A-Z][A-Z ]+[A-Z]|Derek parked it)', text)
                blocked = (m.group(1).strip() if m else 'see text (was in the Waiting list)')
            search = ''
            if status == 'done':
                m = re.search(r'TTS-\d{4}', text[:300])
                search = m.group(0) if m else ''
            meta = {'id': None, 'title': title_of(text), 'status': status, 'slot': s, 'who': w,
                    'size': 'large' if re.search(r'large|two runs|\[thread', text[:200]) else 'small',
                    'priority': pri, 'blocked_by': blocked, 'added': first_date(text, today),
                    'source': f'ledger section "{label}" (moved to hunts/ {today})',
                    'claims': [claim] if claim else [], 'search': search, 'result': ''}
            rows.append((meta, text))
    os.makedirs(os.path.join(out, 'queue'), exist_ok=True)
    for i, (meta, text) in enumerate(rows, 1):
        meta['id'] = f'Q-{i:04d}'
        with open(os.path.join(out, 'queue', meta['id'] + '.md'), 'w', encoding='utf-8') as fh:
            fh.write(hq.dump(meta, text + '\n'))
    return len(rows)


def import_hunches(lines, out, today):
    blines = block(lines, '## Hunch leads')
    found = {}
    for text in items(blines):
        m = hq_line(text)
        if not m:
            continue
        ids, status_raw, rest = m
        first = ids[0]
        parts = [p.strip().lower() for p in status_raw.split(',')]
        settled = parts[0] in hq.VERDICTS
        src = re.match(r'\s*\((TTS-\d{4}|DR4 scouting)[,)]\s*([^)]*)\)?', rest)
        raised = src.group(1) if src else (f'TTS-{first[2:]}' if len(first) == 6 else 'DR4 scouting')
        meta = {'id': first, 'also': ids[1:], 'status': 'done' if settled else 'open',
                'size': parts[1] if len(parts) > 1 and parts[1] in ('small', 'large') else 'small',
                'raised_by': raised, 'name': (src.group(2).strip() if src else ''),
                'added': first_date(text, today), 'claims': []}
        if settled:
            t = re.search(r'tested in (TTS-\d{4})', rest)
            a = re.search(r'Astrobot:\s*(\w+)', rest)
            meta.update(verdict=parts[0], tested_in=t.group(1) if t else '', astrobot=a.group(1) if a else '')
        if first in found:      # a settled line and its old open line: keep both texts, settled wins
            old_meta, old_text = found[first]
            if settled:
                found[first] = (meta, text + '\n\nOriginal lead:\n' + old_text)
            else:
                found[first] = (old_meta, old_text + '\n\nOriginal lead:\n' + text)
        else:
            found[first] = (meta, text)
    os.makedirs(os.path.join(out, 'hunches'), exist_ok=True)
    for hid, (meta, text) in found.items():
        meta['source'] = f'ledger section "Hunch leads" (moved to hunts/ {today})'
        with open(os.path.join(out, 'hunches', hid + '.md'), 'w', encoding='utf-8') as fh:
            fh.write(hq.dump(meta, text + '\n'))
    return len(found)


def hq_line(text):
    m = re.match(r'^- (H-\d{4,6}(?:\s*/\s*(?:H-)?\d{4,6})*)\s*\[([^\]]+)\](.*)$', text, re.S)
    if not m:
        return None
    nums = re.findall(r'\d{4,6}', m.group(1))
    return ['H-' + n for n in nums], m.group(2), m.group(3)


def renamed_map(root=hq.ROOT):
    p = os.path.join(root, 'docs', 'renamed_folders.csv')
    out = {}
    if os.path.exists(p):
        import csv
        with open(p, encoding='utf-8') as fh:
            for r in csv.reader(fh):
                if len(r) >= 2:
                    out[r[0].strip().rstrip('/').split('/')[-1]] = r[1].strip().rstrip('/').split('/')[-1]
    return out


def import_findings(lines, out, today):
    texts = items(block(lines, '## Findings'))
    ren = renamed_map()
    groups = {}
    for i, text in enumerate(texts, 1):
        for rx, title, gate in FINDING_RULES:
            if re.search(rx, text):
                key = (title, gate)
                break
        else:
            key = (title_of(text), '')
        refs = re.findall(r'TTS-\d{4}', text[:200]) or re.findall(r'TTS-\d{4}', text)
        if not refs:
            for folder in re.findall(r'searches/([\w.-]+)', text):
                if folder in ren:
                    refs = [ren[folder]]
                    break
        ref = refs[0] if refs else f'ledger finding {i} ({first_date(text, today)})'
        groups.setdefault(key, []).append((ref, text))
    os.makedirs(os.path.join(out, 'findings'), exist_ok=True)
    for n, ((title, gate), rows) in enumerate(groups.items(), 1):
        seen_in = list(dict.fromkeys(r for r, _ in rows))
        done = all(t.startswith('- [DONE') for _, t in rows)
        meta = {'id': f'F-{n:04d}', 'title': title, 'status': 'done' if done else 'open', 'gate': gate,
                'seen_in': seen_in, 'seen_count': len(seen_in), 'fix': '',
                'source': f'ledger section "Findings for the regression-gate baseline scorecard" (moved to hunts/ {today})'}
        body = '\n'.join(t for _, t in rows) + '\n'
        with open(os.path.join(out, 'findings', meta['id'] + '.md'), 'w', encoding='utf-8') as fh:
            fh.write(hq.dump(meta, body))
    return len(groups)


def import_ledger(ledger, out=hq.HUNTS, now=None):
    now = now or hq.utcnow()
    today = now.strftime('%Y-%m-%d')
    with open(ledger, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    for sub in ('queue', 'hunches', 'findings'):
        d = os.path.join(out, sub)
        if os.path.isdir(d):
            shutil.rmtree(d)        # re-runnable: the import rebuilds from the ledger each time
    res = {'queue': import_queue(lines, out, now, today), 'hunches': import_hunches(lines, out, today),
           'findings': import_findings(lines, out, today)}
    os.makedirs(os.path.join(out, 'archive'), exist_ok=True)
    shutil.copyfile(ledger, os.path.join(out, 'archive', f'LEDGER-{today}.md'))
    res['archive'] = f'hunts/archive/LEDGER-{today}.md'
    return res
