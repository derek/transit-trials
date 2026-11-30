"""Legacy planet runs 2 and 3 (before the shared toolkit): signals whose FIRST failed gate was the flatness test.
Their search scores (SDE) came from older code and are not comparable with today's cutoffs, so here the score gate is
information only: a signal that passes every OTHER current gate becomes a lead for a proper toolkit re-search,
never a candidate on its own. Run 2's upside-down list is re-measured identically."""
import sys, json, pandas as pd
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remeasure import job, jsonable
from multiprocessing import Pool
B = '/mnt/project-files/discovery-tess-planets/'
jobs = {}
for fn, inv in [('candidate2/data/gate_log.csv', False), ('candidate2/data/gate_log_inv.csv', True)]:
    d = pd.read_csv(B + fn); d = d[d['fail'].astype(str).str.startswith('G1 OOT')]
    for r in d.itertuples():
        jobs.setdefault((int(r.tic), inv), []).append((f'run2:{fn}#{r.tic}#{r.P:.6f}', dict(P=float(r.P), dur=float(r.dur_h) / 24, sde=float(r.sde), mode='coherent'), None))
for fn in ['candidate3/data/gate_top.csv', 'candidate3/data/gate_r2.csv', 'candidate3/data/gate_v2extra.csv']:
    d = pd.read_csv(B + fn); d = d[d['result'].astype(str).str.contains('out-of-transit')]
    for r in d.itertuples():
        k = f'run3:{fn}#{r.tic}#{r.P:.6f}'
        if any(k.split('#', 1)[1] == x[0].split('#', 1)[1] for x in jobs.get((int(r.tic), False), [])): continue
        jobs.setdefault((int(r.tic), False), []).append((k, dict(P=float(r.P), dur=float(r.dur_h) / 24, sde=None, mode='coherent'), None))
J = [(t, i, it) for (t, i), it in jobs.items()]
print(sum(len(j[2]) for j in J), 'signals', len(J), 'stars', flush=True)
with Pool(4) as p, open('legacy_out.jsonl', 'a') as fh:
    for res in p.imap_unordered(job, J):
        for r in res: fh.write(json.dumps(jsonable(r)) + '\n')
        fh.flush()
print('done')
