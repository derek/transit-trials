"""Per-score search cutoffs from the upside-down null (same rule as toolkit-validation's periodic_cutoffs.py):
cutoff = the largest SDE of any upside-down signal that passes every other gate (G0* gates left out; a copy
of a stronger signal in the same star is judged with its original). Never below the vetting floor.

  python3 cutoffs.py NULL_TRIAGE.jsonl[.gz] NULL_SEARCH.jsonl[.gz] OUT.json [--floor 12]
"""
import gzip, json, sys

FLOOR = float(sys.argv[sys.argv.index('--floor') + 1]) if '--floor' in sys.argv else 12.0


def rows(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt') as fh:
        return [json.loads(l) for l in fh if l.strip()]


def passes_except_g0(r):
    return all(o[1] == 'pass' for o in r['outcomes'] if not o[0].startswith('G0'))


if __name__ == '__main__':
    N = [r for r in rows(sys.argv[1]) if 'outcomes' in r]
    S = rows(sys.argv[2])
    out = dict(floor=FLOOR, n_null_stars_searched=len({r['tic'] for r in S}), cutoffs={}, null_passing={})
    for m in ('semi', 'coherent'):
        v = [r for r in N if r['peak']['mode'] == m]
        ok = sorted(((r['peak']['sde'], r['tic'], r['vet']['P'], r.get('dup_of')) for r in v if passes_except_g0(r)), reverse=True)
        out['cutoffs'][m] = round(max([FLOOR] + [x[0] for x in ok]), 2)
        out['null_passing'][m] = dict(n_vetted=len(v), n_passing=len(ok),
                                      passing=[dict(sde=round(s, 2), tic=t, P=round(P, 4), dup_of=d) for s, t, P, d in ok])
        out['null_passing'][m]['highest_sde_any'] = round(max((r['peak']['sde'] for r in v), default=0), 2)
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
    print(json.dumps(out, indent=1))
