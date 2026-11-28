"""Restarts of the whole route (step-2 timing search, then the full fit) from random outer orbits (period 450-900 d, any eccentricity up to 0.6, any tilt and
node, third-star mass 0.2-2 Suns), inner orbit from step 1 only. Does every route end at the same answer?
Usage: multistart.py <first seed> <n>.  Output: $T3_WORK/multistart_<seed>.json (merged into ../data/multistart.json)"""
from common import *
from multiprocessing import Pool
import timing_search as S
p0 = json.load(open(WORK+'/inner.json'))
def one(seed):
    t0 = time.time(); s = S.one(seed)          # the search draws its random outer orbit from the same seed
    if 'x' not in s: return dict(seed=seed, err=s.get('err'))
    start = dict(p0); start.update(s['start']); p = dict(p0); p.update(s['x'])
    try: p, r = refine(p, rounds=5, max_nfev=120)
    except Exception as ex: return dict(seed=seed, err=repr(ex))
    o = dict(seed=seed, search_chi2=s['chi2'], chi2=chi2(p), chi2_prior=float(np.sum(pr([p[n] for n in N])**2)), mutual=mutual(p), e2=e_w(p, '2')[0], start={k: start[k] for k in ('m3', 'P2', 'Tp2', 'h2', 'k2', 'i2', 'O2')}, p=p, sec=time.time()-t0)
    json.dump(o, open(WORK+f'/multistart_{seed}.json', 'w'), indent=1); return o
if __name__ == '__main__':
    a, n = int(sys.argv[1]), int(sys.argv[2])
    with Pool(4) as pool:
        for o in pool.imap_unordered(one, range(a, a+n)):
            if 'err' in o: print(o); continue
            p = o['p']; print(o['seed'], 'start P2', round(o['start']['P2']), 'm3', round(o['start']['m3'], 2), '-> chi2', round(o['chi2'], 1), 'mutual', round(o['mutual'], 1), {k: round(p[k], 3) for k in ('m3', 'P2', 'i2', 'O2', 'l3')}, round(o['sec']), flush=True)
