"""Polish multistart / step-3 end points with more rounds, to see which separate answers are real minima.
Usage: polish.py <json> ...   Output: $T3_WORK/polish_<name>.json"""
from common import *
from multiprocessing import Pool
def one(fn):
    o = json.load(open(fn)); p = dict(o.get('p', o)); c0 = chi2(p); t0 = time.time()
    p, r = refine(p, rounds=12, max_nfev=200, tol=0.2)
    out = dict(start=os.path.basename(fn), chi2_start=c0, chi2=chi2(p), chi2_prior=float(np.sum(pr([p[n] for n in N])**2)), mutual=mutual(p), p=p, sec=time.time()-t0)
    json.dump(out, open(WORK+'/polish_'+os.path.basename(fn), 'w'), indent=1); return out
if __name__ == '__main__':
    with Pool(4) as pool:
        for o in pool.imap_unordered(one, sys.argv[1:]):
            p = o['p']; print(o['start'], round(o['chi2_start']), '->', round(o['chi2'], 1), 'prior', round(o['chi2_prior'], 1), 'mutual', round(o['mutual'], 1), {k: round(p[k], 3) for k in ('m1', 'm2', 'm3', 'P2', 'i2', 'l3')}, round(o['sec']), flush=True)
