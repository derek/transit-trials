"""How many sealed grades are left on each blind set and group (Derek, 9 Dec 2026).

Reads only the count of grade folders and retirements through tools/blind_budget.py; it never opens a sealed key or
a per-star file. Prints a table, or writes docs/BLIND_GRADES_LEFT.md with --write. Re-run it after every grade or
retirement (the scoring scripts' totals say when).

    python3 tools/blind_grades_left.py [--root /mnt/project-files/blind-test] [--write]
"""
import argparse, os, sys, time

sys.path.insert(0, os.path.dirname(__file__))
import blind_budget as bb

MODES = ('given', 'search')
# set -> (what it is, groups graded one by one, note). Sets A-C were spent before reusable grading began (7 Dec 2026):
# one grade each, per-star results read, so nothing is left to grade on them.
SETS = {
    'A': ('FBS-A, TTS-0195', None, 'spent: graded once, results read before reusable grading'),
    'B': ('FBS-B, TTS-0199', None, 'spent: graded, results read before reusable grading'),
    'C': ('FBS-C, TTS-0209', None, 'spent: restless-star set, results read before reusable grading'),
    'D': ('FBS-D, TTS-0228', ('single', 'multi'), 'open: giants vs giant false positives (single), several planets (multi)'),
    'E': ('FBS-E, TTS-0231', ('giant', 'small', 'multi'), 'open: lightly touched and development-half planets mixed in'),
    'F': ('FBS-F, TTS-0271', ('small', 'giant', 'multi'), 'Kepler stars: cannot be graded until DIPLO reads Kepler'),
}
DEFAULT_ROOT = '/mnt/project-files/blind-test'


def rows(root=DEFAULT_ROOT, sets=SETS, budget=bb.BUDGET):
    out = []
    for key, (label, groups, note) in sets.items():
        path = os.path.join(root, f'FBS-{key}')
        if not os.path.isdir(path):
            out.append(dict(set=key, label=label, slot=None, used=None, left=None, note='not found: ' + note))
            continue
        st = bb.status(path, budget)
        if groups is None:
            out.append(dict(set=key, label=label, slot=None, used=None, left=0, note=note))
            continue
        for g in groups:
            for m in MODES:
                s = st.get(f'{g}-{m}', dict(used=0, retired=None))
                left = 0 if s['retired'] else max(budget - s['used'], 0)
                n = note if (g, m) == (groups[0], MODES[0]) else ''
                if s['retired']:
                    n = f'retired: {s["retired"]}'
                out.append(dict(set=key, label=label, slot=f'{g}-{m}', used=s['used'], left=left, note=n))
    return out


def table(rs, budget=bb.BUDGET):
    lines = ['| Set | Group and mode | Grades used | Sealed grades left | Note |', '| --- | --- | --- | --- | --- |']
    for r in rs:
        used = '-' if r['used'] is None else f'{r["used"]} of {budget}'
        left = 'unknown' if r['left'] is None else str(r['left'])
        lines.append(f'| {r["set"]} ({r["label"]}) | {r["slot"] or "whole set"} | {used} | {left} | {r["note"]} |')
    return '\n'.join(lines)


def document(rs):
    return ('# Sealed grades left\n\n'
            f'**In short.** Each group of a sealed blind set gives {bb.BUDGET} grades per mode (`given`, `search`); a retired '
            'group gives none. This page counts folders only: it never opens a key or a per-star result. It is refreshed '
            'with `python3 tools/blind_grades_left.py --write` after every grade or retirement. A line that says "unknown" '
            'is *unmeasured* (the set folder was not readable), never "plenty left". Rules: '
            '[BLIND_TESTS.md](BLIND_TESTS.md#reusable-grading-from-7-dec-2026).\n\n'
            f'Counted {time.strftime("%Y-%m-%d %H:%M", time.gmtime())} UTC.\n\n' + table(rs) + '\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=DEFAULT_ROOT)
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    rs = rows(a.root)
    if a.write:
        out = os.path.join(os.path.dirname(__file__), '..', 'docs', 'BLIND_GRADES_LEFT.md')
        open(out, 'w').write(document(rs))
        print('wrote', os.path.normpath(out))
    print(table(rs))
