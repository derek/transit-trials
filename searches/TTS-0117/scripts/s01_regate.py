"""Re-gate the saved single-dip events of K-dwarf slices 5-7 (TTS-0093/0094/0095, run on single_transit_gates_v2)
under single_transit_gates_v4 (DIPLO 0.2.0 pin), real dips and upside-down bumps identically. No new search.
v4 changes only C10 (quiet star, var_ratio < 2.5 -> < 5.0) and the SES cutoff (sized by star count, never below the
search's own null). Gates are evaluated in order and v2 recorded the FIRST failure, so:
  - events whose first v2 failure is a gate before C10 fail v4 the same way (those gates are unchanged);
  - events that passed C10 under v2 (var_ratio < 2.5) pass it under v4, so their v2 result stands;
  - only events whose first v2 failure was C10 are re-measured and re-evaluated with every v4 gate (incl. A1).
   NUMBA_NUM_THREADS=1 python3 searches/TTS-0117/scripts/s01_regate.py  -> data/regated.jsonl.gz"""
import sys, os, json, gzip
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.abspath(os.path.join(HERE, '../..'))
from multiprocessing import Pool
import pandas as pd
from transit import data, single, sgates, known, asteroid
from transit.outcome import jsonable
CAL = sgates.load(4)
SLICES = ['TTS-0093', 'TTS-0094', 'TTS-0095']


def load_slice(s):
    R = {}
    for l in gzip.open(os.path.join(ROOT, 'searches', s, 'data', 'search.jsonl.gz'), 'rt'):
        r = json.loads(l); R[r['tic']] = r
    R = {t: r for t, r in R.items() if 'dip' in r}
    cams = {t: {int(k): c for k, c in r['cams'].items()} for t, r in R.items()}
    table = single.camera_events({t: [tuple(e) for k in ('dip', 'inv') for e in r[k]] for t, r in R.items()}, cams)
    E = pd.read_csv(os.path.join(ROOT, 'searches', s, 'data', 'events.csv'), keep_default_na=False)
    return R, cams, table, E


def one(args):
    s, tic, evs = args
    R, cams, table, _ = STATE[s]
    out = []
    try:
        L = data.load(tic); st = data.star(tic, gaia=False); kn = known.for_star(tic)
    except Exception as e:
        return [dict(slice=s, tic=tic, error=f'{type(e).__name__}: {e}', n_events=len(evs))]
    for sign, e in evs:
        m = single.metrics(L, e[0], e[1], sign)
        cm = single.common_mode_p(table, tic, e[0], e[4], cams[tic].get(e[4]))
        knd = dict(host=kn['host'], tce_epoch=known.tce_transit_near(kn['tce_epochs'], e[0]))
        ch = sgates.evaluate(m, e, st, cm, knd, None, CAL)
        other = [c for c in ch if c.test not in ('A1', 'SES')]
        ast = None
        if all(c.outcome == 'pass' for c in other):
            ast = asteroid.near(st['ra'], st['dec'], m.get('tc', e[0])) if m.get('ok') else None
            ch = sgates.evaluate(m, e, st, cm, knd, ast, CAL)
        first = next((c for c in ch if c.test != 'SES' and c.outcome != 'pass'), None)
        out.append(dict(slice=s, tic=tic, sign=sign, event=e, metrics=m, rp_re=sgates.derived(m, e, st)['rp_re'],
                        checks=[c.as_dict() for c in ch], pass_all_but_ses=first is None,
                        first_fail=(first.test if first else None), first_fail_outcome=(first.outcome if first else None)))
    return out


STATE = {s: load_slice(s) for s in SLICES}

if __name__ == '__main__':
    jobs = []
    for s in SLICES:
        R, cams, table, E = STATE[s]
        c = E[E.first_fail == 'C10']
        for tic, g in c.groupby('tic'):
            r = R[int(tic)]; evs = []
            for x in g.itertuples():
                sign = 1 if x.kind == 'real' else -1
                pool = r['dip'] if sign == 1 else r['inv']
                e = min(pool, key=lambda e: abs(e[0] - x.t) + abs(e[1] - x.dur_h))   # the saved event itself
                assert abs(e[0] - x.t) < 1e-6 and e[1] == x.dur_h, (s, tic, x.t)
                evs.append((sign, e))
            jobs.append((s, int(tic), evs))
    print('stars to re-measure', len(jobs), 'events', sum(len(j[2]) for j in jobs), flush=True)
    with Pool(4) as p, gzip.open(os.path.join(HERE, 'data', 'regated.jsonl.gz'), 'wt') as fh:
        for rows in p.imap_unordered(one, jobs):
            for x in rows:
                fh.write(json.dumps(jsonable(x)) + '\n'); fh.flush()
    print('done', flush=True)
