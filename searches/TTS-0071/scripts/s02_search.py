"""Toolkit periodic search (tools/transit, unchanged) on every sample star, real and upside-down, identical
settings (same mask_above for both). Writes data/search.jsonl and data/search_inv.jsonl (resumable)."""
import os, sys, json
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pandas as pd
from transit import pipeline
from transit.outcome import jsonable
MASK = dict(semi=12.0, coherent=14.86)          # periodic_gates_v6 G0_stat frozen cuts

def job(a):
    tic, inv = a
    return inv, pipeline.search_star(tic, invert=inv, mask_above=MASK)

if __name__ == '__main__':
    tics = pd.read_csv(os.path.join(HERE, '..', 'data/sample.csv')).tic.astype(int).tolist()
    outs = {False: os.path.join(HERE, '..', 'data/search.jsonl'), True: os.path.join(HERE, '..', 'data/search_inv.jsonl')}
    done = {k: pipeline._done(v) for k, v in outs.items()}
    todo = [(t, inv) for t in tics for inv in (False, True) if t not in done[inv]]
    fh = {k: open(v, 'a') for k, v in outs.items()}
    with Pool(4) as p:
        for i, (inv, r) in enumerate(p.imap_unordered(job, todo)):
            fh[inv].write(json.dumps(jsonable(r)) + '\n'); fh[inv].flush()
            print(i + 1, len(todo), r['tic'], inv, r.get('error', ''), flush=True)
