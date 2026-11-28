"""Fake brightenings: plant one pulse (toolkit inject.single with negative depth = a brightening) into each
star's real light curve, then run the same flipped search. Amplitudes 0.05, 0.1, 0.3, 1%, duration = the
star's predicted pulse length (clipped to 2-15 h). Found = an event within one duration of the planted time that passes the same quality gates as
the real events and beats the null cutoff (s04). Writes data/inject.jsonl."""
import sys, os, json, numpy as np, pandas as pd, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, HERE)
from transit import data, single, inject, sgates, outcome
from s02_search import flip
AMPS = [0.0005, 0.001, 0.003, 0.01]
CAL = sgates.load(2)
USE = {'C0', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C10', 'C9'}   # same quality gates as s04 applies to real and null events

def one(args):
    tic, dur_h, seed = args
    rng = np.random.default_rng(seed); out = []
    try:
        L = data.load(int(tic))
    except Exception as e:
        return [dict(tic=int(tic), error=str(e)[:100])]
    dur = float(np.clip(dur_h, 2, 15))
    for a in AMPS:
        tc = float(inject.random_good_time(L, rng, edge=1.0))
        L2 = inject.single(L, tc, dur, -a)
        ev = single.search(flip(L2), thr=5.0, maxev=10)
        hit = [e for e in ev if abs(e[0] - tc) < dur / 24]
        ff = 'not found'
        if hit:
            e = max(hit, key=lambda e: e[3]); m = single.metrics(flip(L2), e[0], e[1])
            fails = [c.test for c in sgates.evaluate(m, e, {}, None, {}, None, CAL) if c.test in USE and c.outcome != outcome.PASS]
            ff = fails[0] if fails else ''
        out.append(dict(tic=int(tic), amp=a, dur_h=dur, tc=tc, ses=max([e[3] for e in hit], default=0.0),
                        ev_dur_h=(max(hit, key=lambda e: e[3])[1] if hit else None), first_fail=ff))
    return out

if __name__ == '__main__':
    R = [json.loads(l) for l in open(os.path.join(HERE, '../data/search.jsonl'))]
    R.sort(key=lambda r: r['tic'])
    out = os.path.join(HERE, '../data/inject.jsonl')
    done = {json.loads(l)['tic'] for l in open(out)} if os.path.exists(out) else set()
    todo = [(r['tic'], r['dur_pred_h'], 1000 + i) for i, r in enumerate(R) if 'error' not in r and r['tic'] not in done]
    with mp.Pool(4) as p, open(out, 'a') as fh:
        for o in p.imap_unordered(one, todo):
            for x in o: fh.write(json.dumps(x) + '\n')
            fh.flush()
