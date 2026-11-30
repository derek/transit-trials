"""Compare one star's result from two runs (an older and a newer DIPLO), test by test.

Started as the switch-over rule (docs/DECISIONS.md, 28-29 Nov 2026: every existing case re-run on the Transit
Trials toolkit and on DIPLO had to get the same verdict). Since the switch (30 Nov 2026, PR #291) it is the DIPLO
upgrade check: the GitHub workflow .github/workflows/diplo-cases.yml runs the pinned DIPLO and a newer one on each
case in tests/data/diplo_case_reruns.csv and calls this script. The first run is called "tt" in the files below
(the old side), the second "dp" (the new side).

    python3 tools/diplo_compare.py one TT_FOLDER DIPLO_FOLDER --case TTC-0007 --out cmp.json
    python3 tools/diplo_compare.py summary cmp1.json cmp2.json ... --expect tests/data/diplo_case_reruns.csv

A run that wrote no results.json (a crash, an outage, a time-out) is "not measured", never "same".
"""
import argparse
import json
import os
import sys

NUMBER_TOL = 1e-9          # relative: identical code on identical data gives identical numbers


def checks(results):
    """{test id: (outcome, value)} for every test anywhere in a results.json."""
    out = {}

    def walk(x):
        if isinstance(x, dict):
            if 'test' in x and 'outcome' in x:
                out.setdefault(x['test'], (x['outcome'], x.get('value')))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(results)
    return out


def _load(folder):
    path = os.path.join(folder, 'results.json')
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _same_number(a, b):
    if a == b:
        return True
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return False
    return abs(a - b) <= NUMBER_TOL * max(abs(a), abs(b), 1e-300)


def compare(tt, dp):
    """dict(status=same|differs|not measured, tier_tt, tier_dp, outcome_diffs, number_diffs)."""
    if tt is None or dp is None:
        return dict(status='not measured', tier_tt=(tt or {}).get('result'), tier_dp=(dp or {}).get('result'),
                    why='no results.json from ' + ' and '.join(n for n, r in (('Transit Trials', tt), ('DIPLO', dp))
                                                               if r is None),
                    outcome_diffs=[], number_diffs=[])
    a, b = checks(tt), checks(dp)
    outcome_diffs, number_diffs = [], []
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x is None or y is None or x[0] != y[0]:
            outcome_diffs.append(dict(test=k, tt=x and x[0], dp=y and y[0]))
        elif not _same_number(x[1], y[1]):
            number_diffs.append(dict(test=k, tt=x[1], dp=y[1]))
    same = tt.get('result') == dp.get('result') and not outcome_diffs
    return dict(status='same' if same else 'differs', tier_tt=tt.get('result'), tier_dp=dp.get('result'),
                outcome_diffs=outcome_diffs, number_diffs=number_diffs)


def summary(rows, names=('Transit Trials', 'DIPLO')):
    n = len(rows)
    same = sum(r['status'] == 'same' for r in rows)
    lines = [f'**{same} of {n} cases give the same verdict and the same outcome on every test.**', '',
             f'| Case | {names[0]} | {names[1]} | Result | Tests that differ | Numbers that differ |',
             '| --- | --- | --- | --- | --- | --- |']
    for r in rows:
        od = ', '.join(f"`{d['test']}` {d['tt']}/{d['dp']}" for d in r['outcome_diffs']) or '-'
        nd = ', '.join(f"`{d['test']}`" for d in r['number_diffs']) or '-'
        lines.append(f"| {r.get('case', '?')} {r.get('name', '')} | {r['tier_tt']} | {r['tier_dp']} | {r['status']} | {od} | {nd} |")
    unmeasured = [r for r in rows if r['status'] == 'not measured']
    if unmeasured:
        lines += ['', f'{len(unmeasured)} not measured: re-run them; a missing run never counts as the same.']
    return '\n'.join(lines), same == n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    one = sub.add_parser('one')
    one.add_argument('tt'); one.add_argument('dp')
    one.add_argument('--case', default=''); one.add_argument('--name', default='')
    one.add_argument('--out', required=True)
    s = sub.add_parser('summary')
    s.add_argument('files', nargs='*')
    s.add_argument('--names', nargs=2, default=('Transit Trials', 'DIPLO'), metavar=('OLD', 'NEW'),
                   help='column names for the two runs (default: Transit Trials, DIPLO)')
    s.add_argument('--expect', help='CSV of every case that should be there (case,name columns); a missing one is not measured')
    a = ap.parse_args(argv)
    if a.cmd == 'one':
        r = compare(_load(a.tt), _load(a.dp))
        r.update(case=a.case, name=a.name)
        with open(a.out, 'w') as fh:
            json.dump(r, fh, indent=1, default=str)
        print(f"{a.case} {a.name}: {r['status']} ({r['tier_tt']} / {r['tier_dp']})")
        return 0
    rows = []
    for f in sorted(a.files):
        with open(f) as fh:
            rows.append(json.load(fh))
    if a.expect:
        import csv
        have = {r.get('case') for r in rows}
        for e in csv.DictReader(open(a.expect)):
            if e['case'] not in have:
                rows.append(dict(case=e['case'], name=e.get('name', ''), status='not measured', tier_tt=None,
                                 tier_dp=None, why='no comparison file (the job failed or timed out)',
                                 outcome_diffs=[], number_diffs=[]))
        rows.sort(key=lambda r: r.get('case', ''))
    if not rows:
        print('nothing to compare: not measured')
        return 1
    text, all_same = summary(rows, tuple(a.names))
    print(text)
    return 0 if all_same else 1


if __name__ == '__main__':
    sys.exit(main())
