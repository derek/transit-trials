"""TTS-0282 (Q-0021): periodic search of young stars via QLP light curves, real and upside-down. python3 s1_search.py OUT NP"""
import sys, os, json, time
from multiprocessing import Pool
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trials/tools'))
import hunt_kit as hk
import pandas as pd
from transit import pipeline
from transit.outcome import jsonable
OUT = sys.argv[1]; NP = int(sys.argv[2])
def one(tic):
    out = []
    with hk.loader_for_pipeline(None):
        for inv in (False, True):
            t0 = time.time()
            try: r = pipeline.search_star(int(tic), invert=inv)
            except Exception as e: r = dict(tic=int(tic), error=f'{type(e).__name__}: {e}'[:200])
            r['invert'] = inv; r['secs'] = time.time() - t0
            out.append(jsonable(r))
    return out
if __name__ == '__main__':
    tics = pd.read_csv(f'{OUT}/to_hunt.csv').tic.astype(int).tolist()
    if len(sys.argv) > 3: tics = tics[:int(sys.argv[3])]
    done = set()
    for fn in ('search.jsonl',):
        if os.path.exists(f'{OUT}/{fn}'): done = {json.loads(l)['tic'] for l in open(f'{OUT}/{fn}')}
    todo = [t for t in tics if t not in done]
    with Pool(NP) as p, open(f'{OUT}/search.jsonl', 'a') as A, open(f'{OUT}/search_inv.jsonl', 'a') as B:
        for i, rows in enumerate(p.imap_unordered(one, todo)):
            A.write(json.dumps(rows[0], default=str) + '\n'); B.write(json.dumps(rows[1], default=str) + '\n'); A.flush(); B.flush()
            print(i + 1, len(todo), time.strftime('%H:%M:%S'), flush=True)
