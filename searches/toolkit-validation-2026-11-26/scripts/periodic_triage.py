"""Vet every search peak above an SDE floor (stores the vet records; gates are re-applied offline).

  python3 periodic_triage.py SEARCH.jsonl OUT.jsonl [--invert] [--floor 8]
"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../tools'))
import gates
from transit import pipeline
from transit.outcome import jsonable

INV = '--invert' in sys.argv
FLOOR = float(sys.argv[sys.argv.index('--floor') + 1]) if '--floor' in sys.argv else 8.0
CAL = gates.load('periodic_gates', 2)


def one(rec):
    try:
        return pipeline.triage_star(rec, CAL, invert=INV, sde_floor=FLOOR)
    except Exception as e:
        return [dict(tic=rec['tic'], error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]


if __name__ == '__main__':
    recs = [json.loads(l) for l in open(sys.argv[1])]
    with Pool(int(os.environ.get('NPROC', 2))) as p, open(sys.argv[2], 'w') as fh:
        for rows in p.imap_unordered(one, recs):
            for r in rows:
                fh.write(json.dumps(jsonable(r)) + '\n')
