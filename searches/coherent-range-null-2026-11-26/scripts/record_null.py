"""Write the null run to the shared verdicts table: one 'search.screened' row per star and one row per
gate for every vetted upside-down signal (data_kind='inverted').

  TT_MODEL=<model id> python3 record_null.py NULL_SEARCH.jsonl[.gz] NULL_TRIAGE.jsonl[.gz]
"""
import gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../tools'))
import gates  # noqa: E402
from transit import record  # noqa: E402


def rows(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt') as fh:
        return [json.loads(l) for l in fh if l.strip()]


if __name__ == '__main__':
    cal = gates.load('periodic_gates', 5)
    rec = record.Recorder(sample='coherent-range-null-2026-11-26', threshold_version='periodic_gates_v5',
                          model=os.environ['TT_MODEL'], data_kind='inverted',
                          source='searches/coherent-range-null-2026-11-26')
    T = rows(sys.argv[2])
    by = {}
    for r in T:
        by.setdefault(r['tic'], []).append(r)
    for s in rows(sys.argv[1]):
        v = by.get(s['tic'], [])
        rec.screened(s['tic'], len(v), max((p['sde'] for p in s['peaks']), default=None))
        for r in v:
            res = gates.evaluate(r['vet'], r['star'], [], [], cal)
            rec.periodic(r['tic'], 'P=%.5fd' % r['vet']['P'], res)
    print(rec.flush())
