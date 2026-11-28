#!/usr/bin/env python3
"""Export each case star's rows from the shared verdicts table to cases/TTC-NNNN/verdicts.json.

The verdicts table (docs/verdicts.md) lives outside the repo. This copies the
rows for stars that have a case folder, read-only, so the website can show the
machine-recorded test log. Run by hand:  python3 site/tools/export_verdicts.py
"""
import datetime, glob, json, math, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd  # noqa: E402

COLS = ['signal_id', 'data_kind', 'test', 'value', 'threshold', 'outcome', 'reason', 'sample',
        'threshold_version', 'run_id', 'date', 'superseded']


def clean(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ''
    if isinstance(v, float):
        return float(f'{v:.5g}')
    return str(v)


meaning = {r['name']: r['meaning'] for _, r in vd.tests().iterrows()}
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import case_ids  # noqa: E402
for tic, folder in sorted(case_ids.cases(ROOT).items(), key=lambda kv: kv[1]):
    d = os.path.join(ROOT, 'cases', folder)
    t = vd.lookup(tic)
    rows = [{c: clean(r.get(c)) for c in COLS} for _, r in t.iterrows()]
    for r in rows:
        r['meaning'] = meaning.get(r['test'], '')
    out = {'tic': tic, 'exported_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
           'source': 'shared verdicts table (docs/verdicts.md), exported by site/tools/export_verdicts.py',
           'rows': rows}
    with open(os.path.join(d, 'verdicts.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print(tic, len(rows))
