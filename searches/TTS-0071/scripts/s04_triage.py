"""Vet every search peak and run the frozen periodic gates (periodic_gates_v6) on real and upside-down runs
alike (pipeline.triage_star, candidate_rows, null_cutoffs: identical handling, dup_of copies dropped).
Writes data/triage.jsonl (one line per star and run) and data/null_cutoffs.json."""
import os, sys, json
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates
from transit import pipeline
from transit.outcome import jsonable
CAL = gates.load('periodic_gates', 6)
D = os.path.join(HERE, '..', 'data')

def job(a):
    rec, inv = a
    try:
        return inv, rec['tic'], pipeline.triage_star(rec, CAL, invert=inv)
    except Exception as e:
        return inv, rec['tic'], [dict(tic=rec['tic'], error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]

if __name__ == '__main__':
    todo = []
    for inv, name in ((False, 'search.jsonl'), (True, 'search_inv.jsonl')):
        for line in open(os.path.join(D, name)):
            todo.append((json.loads(line), inv))
    res = {False: [], True: []}
    with open(os.path.join(D, 'triage.jsonl'), 'w') as fh, Pool(4) as p:
        for inv, tic, rows in p.imap_unordered(job, todo):
            res[inv].append(rows)
            fh.write(json.dumps(jsonable(dict(tic=tic, invert=inv, rows=rows))) + '\n'); fh.flush()
            print(tic, inv, len(rows), flush=True)
    cuts, passers = pipeline.null_cutoffs(res[True], CAL)
    json.dump(jsonable(dict(cuts=cuts, frozen=dict(CAL['gates'][0]['cut_by']['cuts']),
                            null_passers=[dict(tic=r['tic'], P=r['vet']['P'], sde=r['vet'].get('sde'),
                                               mode=r['vet'].get('search_mode')) for r in passers])),
              open(os.path.join(D, 'null_cutoffs.json'), 'w'), indent=1)
    print(cuts, len(passers))
