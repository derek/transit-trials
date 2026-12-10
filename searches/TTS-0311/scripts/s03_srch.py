"""Toolkit periodic search (DIPLO pinned, unchanged) on each sample star, real and upside-down, identical settings,
periods 0.5-80 d (covers every Gaia SB1 period here, 1.2-35.5 d, its half and its double).
mask_above = frozen periodic_gates_v8 search cuts."""
import os, sys, json
from multiprocessing import Pool
import pandas as pd
import gates
from transit import data, periodic
from transit.outcome import jsonable
CAL = gates.load('periodic_gates', 11)
MASK = dict(CAL['gates'][0]['cut_by']['cuts'])
def job(tic):
    out = []
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        for inv in (False, True):
            r = periodic.search(L, st, invert=inv, pmin=0.5, pmax=62.0, mask_above=MASK); r['tic'] = int(tic); out.append(r)
    except Exception as e:
        err = f'{type(e).__name__}: {e}'[:300]
        out = [dict(tic=int(tic), invert=inv, error=err) for inv in (False, True)]
    return out
if __name__ == '__main__':
    print(MASK, flush=True)
    s = pd.read_csv('sample.csv'); tics = s[s.tic.notna()].tic.astype(int).drop_duplicates().tolist()
    import os
    done = {json.loads(l)['tic'] for l in open('search.jsonl')} if os.path.exists('search.jsonl') else set()
    tics = [t for t in tics if t not in done]
    with open('search.jsonl', 'a') as fh, Pool(4) as p:
        for i, rs in enumerate(p.imap_unordered(job, tics)):
            for r in rs: fh.write(json.dumps(jsonable(r)) + '\n')
            fh.flush(); print(i + 1, len(tics), rs[0]['tic'], rs[0].get('error', ''), flush=True)
    open('search.done', 'w').write('ok')
