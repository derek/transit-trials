"""Vet every search peak above an SDE floor with periodic_gates_v6 (real and upside-down).
  python3 triage.py RUN_DIR [--floor 8]   -> RUN_DIR/triage.jsonl, triage_inv.jsonl
"""
import glob, json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import gates
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
from transit import pipeline
from transit.outcome import jsonable
if '--qlp' in sys.argv:                       # QLP light curves through the adapter (no toolkit change)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import qlp; qlp.install()
RUN = sys.argv[1]
FLOOR = float(sys.argv[sys.argv.index('--floor') + 1]) if '--floor' in sys.argv else 8.0
CAL = gates.load('periodic_gates', 6)

def one(a):
    rec, inv = a
    try:
        return pipeline.triage_star(rec, CAL, invert=inv, sde_floor=FLOOR)
    except Exception as e:
        return [dict(tic=rec['tic'], invert=inv, error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]

if __name__ == '__main__':
    for inv, pat, out in ((True, 'search_inv_*.jsonl', 'triage_inv.jsonl'), (False, 'search_[0-9]*.jsonl', 'triage.jsonl')):
        recs = [json.loads(l) for f in sorted(glob.glob(os.path.join(RUN, pat))) for l in open(f)]
        with Pool(2) as p, open(os.path.join(RUN, out), 'w') as fh:
            for rows in p.imap_unordered(one, [(r, inv) for r in recs]):
                for r in rows:
                    fh.write(json.dumps(jsonable(r)) + '\n')
        print(out, len(recs), flush=True)
