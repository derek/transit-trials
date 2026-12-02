"""Fake companions: plant one Jupiter-size and one Saturn-size dip (toolkit inject.single) in each measured star's
QLP light curve at a random good time, depth from TTS-0042's estimate for that star (depth_1rj; Saturn = 0.7x),
duration = TTS-0042's predicted duration clipped to 2-15 h; run the same search. Found = an event within one duration of the
planted time that passes the same quality gates as real events and beats the null cutoff (s04). Writes inject.jsonl."""
import sys, os, json, numpy as np, pandas as pd, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s02_search import data, single, OUT
from transit import inject, sgates, outcome
CAL = sgates.load(4)
USE = {'C0', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C10', 'C9'}

def one(args):
    tic, depth, dur_h, seed = args
    rng = np.random.default_rng(seed); out = []
    try:
        L = data.load(int(tic))
    except Exception as e:
        return [dict(tic=int(tic), error=str(e)[:100])]
    dur = float(np.clip(dur_h, 2, 15))
    for size, a in (('jupiter', depth), ('saturn', 0.7 * depth)):
        a = float(min(a, 0.5))
        tc = float(inject.random_good_time(L, rng, edge=1.0))
        L2 = inject.single(L, tc, dur, a)
        ev = single.search(L2, thr=5.0, maxev=10)
        hit = [e for e in ev if abs(e[0] - tc) < dur / 24]
        ff = 'not found'
        if hit:
            e = max(hit, key=lambda e: e[3]); m = single.metrics(L2, e[0], e[1])
            fails = [c.test for c in sgates.evaluate(m, e, {}, None, {}, None, CAL) if c.test in USE and c.outcome != outcome.PASS]
            ff = fails[0] if fails else ''
        out.append(dict(tic=int(tic), size=size, depth=a, dur_h=dur, tc=tc, ses=max([e[3] for e in hit], default=0.0),
                        ev_dur_h=(max(hit, key=lambda e: e[3])[1] if hit else None), first_fail=ff))
    return out

if __name__ == '__main__':
    R = sorted([json.loads(l) for l in open(f'{OUT}/search.jsonl')], key=lambda r: r['tic'])
    S = pd.read_csv(f'{OUT}/sample_all_solutions.csv').drop_duplicates('tic').set_index('tic')
    path = f'{OUT}/inject.jsonl'
    done = {json.loads(l)['tic'] for l in open(path)} if os.path.exists(path) else set()
    todo = [(r['tic'], float(S.loc[r['tic'], 'depth_1rj']), float(S.loc[r['tic'], 'dur_h']), 4000 + i)
            for i, r in enumerate(R) if 'error' not in r and r['tic'] not in done]
    with mp.Pool(int(os.environ.get('NP', 4))) as p, open(path, 'a') as fh:
        for o in p.imap_unordered(one, todo):
            for x in o: fh.write(json.dumps(x) + '\n')
            fh.flush()
