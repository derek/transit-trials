"""How much third light do the eclipses allow? Refit the full model with the main-sequence brightness prior
switched off: l3 free, or l3 held fixed at a set value. Starts from a step-3 fit with l3 pushed to the start value.
Usage: fit_l3.py <start json> <free|value> [value...].  Output: $T3_WORK/fit_l3_<tag>.json"""
from common import *
from multiprocessing import Pool
st = json.load(open(sys.argv[1])); st = st.get('p', st)
nl = lambda q: prior(q, light=False)
def one(tag):
    p = dict(st); free = list(N)
    if tag != 'free': p['l3'] = float(tag); free.remove('l3')
    else: p['l3'] = 0.10      # start away from the fitted value
    t0 = time.time()
    for it in range(3): p, r = fit(p, free, prior=nl, max_nfev=120)
    out = dict(tag=tag, chi2=chi2(p), chi2_prior_nolight=float(np.sum(nl([p[n] for n in N])**2)), l3=p['l3'], l3_ms=l3_model(p), mutual=mutual(p), p=p, sec=time.time()-t0)
    json.dump(out, open(WORK+f'/fit_l3_{tag}.json', 'w'), indent=1); return out
if __name__ == '__main__':
    with Pool(4) as pool:
        for o in pool.imap_unordered(one, sys.argv[2:]):
            p = o['p']; print(o['tag'], 'chi2', round(o['chi2'], 1), 'prior', round(o['chi2_prior_nolight'], 2), 'l3', round(o['l3'], 3), 'MS-star l3 for this m3', round(o['l3_ms'], 3),
                  {k: round(p[k], 3) for k in ('m1', 'm2', 'm3', 'P2', 'i1', 'i2', 'R1', 'R2', 'fr')}, 'mutual', round(o['mutual'], 1), round(o['sec']), flush=True)
