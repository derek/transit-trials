"""Wider search for the outer orbit: the third star's period held fixed at each of a grid of values from 2 to
16 years (the first search covered 4.1-8.8 years), everything else refitted. Three starts per period: the best
fit's other values (the most generous start for a rival), and two random outer orbits. Reports the best
chi2 at each period."""
from tests_common import *
from multiprocessing import Pool
F.LO['P2'] = 600; F.HI['P2'] = 7000
best = json.load(open(BEST)); best = {k: best[k] for k in N}
GRID = [float(x) for x in sys.argv[1].split(',')]
free = [n for n in N if n != 'P2']
def one(arg):
    P2, s = arg; t0 = time.time(); p = dict(best)
    if s > 0: p = random_outer(p, np.random.default_rng(1000*s+int(P2)))
    p['P2'] = P2
    if s == 0: p['Tp2'] = best['Tp2']
    try:
        for it in range(2): p, r = F.fit(p, free, prior=pr, max_nfev=120)
        return dict(P2=P2, start=s, chi2=chi2(p), p=p, sec=time.time()-t0)
    except Exception as ex:
        return dict(P2=P2, start=s, chi2=1e99, err=repr(ex))
if __name__ == '__main__':
    out = []; tag = sys.argv[2]
    with Pool(4) as pool:
        for r in pool.imap_unordered(one, [(P, s) for P in GRID for s in range(3)]):
            out.append(r); print(r['P2'], r['start'], round(r['chi2'], 1), round(r.get('sec', 0)), flush=True)
            json.dump(out, open(WORK+f'/wide_period_{tag}.json', 'w'))
