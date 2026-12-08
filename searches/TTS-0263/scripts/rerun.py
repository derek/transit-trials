"""TTS-0263 (Q-0008): re-judge saved old peaks of 21 stars with the newest cutoffs (periodic_gates_v11).
Saved search peaks of the old searches (data/search.jsonl.gz, search_inv.jsonl.gz), no new search. Real and upside-down alike.
  python3 rerun.py OUT_DIR"""
import sys, json, gzip, os, csv, re
from multiprocessing import Pool
import gates
from transit import pipeline
from transit.outcome import jsonable
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CAL = gates.load('periodic_gates', 11)
sig = [x for x in csv.DictReader(open('/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv'))
       if re.search(r'TTS-0(126|129|13[0-4]|139|14[26]|149|200)$', x['search'].strip()) and x['tic'] != '178534327']
tics = sorted({int(x['tic']) for x in sig}); print(len(tics), 'stars', len(sig), 'signals')
def load(search, name):
    p = f'../../{search}/data/{name}'
    if os.path.exists(p):
        op = gzip.open if p.endswith('.gz') else open
        return [json.loads(l) for l in op(p, 'rt')]
    return []
recs, invs = [], []
for s in sorted({x['search'].strip().split('/')[-1] for x in sig}):
    recs += [r for r in load(s, 'search.jsonl.gz') + load(s, 'search.jsonl') if r['tic'] in tics]
    invs += [r for r in load(s, 'search_inv.jsonl.gz') if r['tic'] in tics]
print(len(recs), 'real records', len(invs), 'inverted')
def one(a):
    r, inv = a
    try: return pipeline.triage_star(r, CAL, invert=inv, sde_floor=8.0)
    except Exception as e: return [dict(tic=r['tic'], invert=inv, error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]
if __name__ == '__main__':
    for inv, rs, fn in ((False, recs, 'triage_v11.jsonl'), (True, invs, 'triage_inv_v11.jsonl')):
        with Pool(4) as p, open(f'{OUT}/{fn}', 'w') as fh:
            for rows in p.imap_unordered(one, [(r, inv) for r in rs]):
                for x in rows: fh.write(json.dumps(jsonable(x), default=str) + '\n')
        print('done', fn, flush=True)
