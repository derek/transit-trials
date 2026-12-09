"""TTS-0275: vet every peak above SDE 8 with periodic_gates_v11, real and upside-down alike, on the QLP curves. python3 s2_triage.py DATA NP"""
import sys, os, json
from multiprocessing import Pool
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trials/tools'))
import hunt_kit as hk, gates
from transit import pipeline
from transit.outcome import jsonable
D = sys.argv[1]; NP = int(sys.argv[2])
CAL = gates.load('periodic_gates', 11)
def one(a):
    rec, inv = a
    if 'peaks' not in rec: return [dict(tic=rec['tic'], invert=inv, error=rec.get('error', 'no peaks'), verdict='UNMEASURED')]
    try:
        with hk.loader_for_pipeline(None):
            return pipeline.triage_star(rec, CAL, invert=inv, sde_floor=8.0)
    except Exception as e:
        return [dict(tic=rec['tic'], invert=inv, error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]
if __name__ == '__main__':
    for inv, src, out in ((True, 'search_inv.jsonl', 'triage_inv.jsonl'), (False, 'search.jsonl', 'triage.jsonl')):
        recs = [json.loads(l) for l in open(f'{D}/{src}')]
        with Pool(NP) as p, open(f'{D}/{out}', 'w') as fh:
            for rows in p.imap_unordered(one, [(r, inv) for r in recs]):
                for r in rows: fh.write(json.dumps(jsonable(r), default=str) + '\n')
        print(out, len(recs), flush=True)
