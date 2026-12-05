"""Errors and controls for the from-scratch orbit fit. argv: npz out.json label.
 - bootstrap: resample passes with replacement, refit from scratch (150);
 - null: single-star residuals shuffled among passes, refit (100): is the orbit improvement beaten by chance?
 - jackknife: drop each calendar year, refit."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0, '/home/user/transit-trials/searches/TTS-0183/scripts')
import bh_gb5 as G
from common import elements
from multiprocessing import Pool
d = dict(np.load(sys.argv[1])); n = len(d['t'])
def sub(idx): return {k: v[idx] for k, v in d.items()}
def one(seed):
    r = np.random.default_rng(seed); idx = np.sort(r.integers(0, n, n))
    try:
        f = G.fit_orbit(sub(idx), n_starts=6, seed=seed)
    except Exception as e:
        return None
    el = elements(f['A'], f['B'], f['F'], f['G'])
    return [f['period'], f['e'], el[0], el[1], f['chi2']]
def nul(seed):
    c = G.shuffled_copy(d, np.random.default_rng(seed))
    return G.fit_orbit(c, n_starts=6, seed=seed)['dchi2']
if __name__ == '__main__':
    with Pool(4) as p:
        B = [b for b in p.map(one, range(1000, 1150)) if b]
        N = p.map(nul, range(2000, 2100))
    B = np.array(B); real = G.fit_orbit(d, n_starts=20, seed=1)
    pct = lambda x: [float(np.percentile(x, q)) for q in (2.5, 50, 97.5)]
    out = dict(label=sys.argv[3], n_pass=n, real_dchi2=real['dchi2'], real_chi2=real['chi2'], dof=n-12,
               null_dchi2_max=float(max(N)), null_dchi2_median=float(np.median(N)), n_null=len(N),
               boot_n=len(B), boot_P_d=pct(B[:, 0]), boot_e=pct(B[:, 1]), boot_a0_mas=pct(B[:, 2]), boot_incl_deg=pct(B[:, 3]))
    yrs = G.calendar_year(d['t']); jk = {}
    for y in np.unique(yrs):
        m = yrs != y; f = G.fit_orbit(sub(m), n_starts=10, seed=3); el = elements(f['A'], f['B'], f['F'], f['G'])
        jk[int(y)] = dict(n=int(m.sum()), P=f['period'], e=f['e'], a0=el[0], incl=el[1])
    out['jackknife'] = jk
    json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out, indent=1))
