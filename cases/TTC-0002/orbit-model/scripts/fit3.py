"""Step 3: full model (every 6-minute point of every eclipse window, plus the Gaia double-lined-orbit and
brightness priors) fitted from the best distinct solutions of the step-2 timing search.
Usage: fit3.py <search json> <first rank> <how many>.  Output: $T3_WORK/fit3_<rank>.json"""
from common import *
from multiprocessing import Pool
p0 = json.load(open(WORK+'/inner.json'))
def starts(fn):
    r = sorted([x for x in json.load(open(fn)) if 'x' in x], key=lambda x: x['chi2']); out = []
    for x in r:
        # distinct = differs from every kept one in m3 by >0.05 or in i2 by >3 deg or in O2 by >3 deg
        if all(abs(x['x']['m3']-y['x']['m3']) > 0.05 or abs(x['x']['i2']-y['x']['i2']) > 3 or abs((x['x']['O2']-y['x']['O2']+180) % 360-180) > 3 for y in out): out.append(x)
    return out
def one(arg):
    rank, x = arg; p = dict(p0); p.update(x['x']); t0 = time.time()
    p['l3'] = max(p['l3'], l3_model(p))
    for it in range(3): p, r = fit(p, list(N), max_nfev=120)
    out = dict(rank=rank, search_chi2=x['chi2'], seed=x['seed'], chi2=chi2(p), chi2_prior=chi2_prior(p), mutual=mutual(p), p=p, sec=time.time()-t0)
    json.dump(out, open(WORK+f'/fit3_{rank}.json', 'w'), indent=1); return out
if __name__ == '__main__':
    S = starts(sys.argv[1]); a, n = int(sys.argv[2]), int(sys.argv[3])
    with Pool(4) as pool:
        for o in pool.imap_unordered(one, [(k, S[k]) for k in range(a, min(a+n, len(S)))]):
            p = o['p']; print(o['rank'], round(o['search_chi2']), '->', round(o['chi2'], 1), 'prior', round(o['chi2_prior'], 2), 'mutual', round(o['mutual'], 1),
                  {k: round(p[k], 3) for k in ('m1', 'm2', 'm3', 'P2', 'i1', 'i2', 'O2', 'R1', 'R2', 'fr', 'l3')}, round(o['sec']), flush=True)
