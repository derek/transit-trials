"""Injection-recovery: what can Gaia's sparse sampling detect?
Uses real DR3 time stamps and real per-point errors of non-candidate DR3 stars.
'DR4-like' = the same star's DR3 time stamps plus a copy shifted by +1038 d (the DR3
baseline), an approximation of 66 months of scanning (true DR4 scanning law not public
past 2017-05). Noise = Gaussian at the star's error x its measured inflation factor.
Box transits of depth D, period P, duration = central duration for star density rho.
Outputs CSV: detected (snr > thr placeholder, recomputed later vs null), period recovered
(best peak or top-10 within 0.2%, incl. 2x and 1/2x)."""
import sys, glob, numpy as np, pandas as pd, multiprocessing as mp
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import gaiats as G
SHIFT = 1038.0
def pool_lcs():
    L = []
    for fn in sorted(glob.glob('/tmp/dr3lc/*.npz')):
        d = np.load(fn, allow_pickle=True)
        for i in np.where(~d['is_cand'])[0][:20]:
            t, f, e = G.from_dr3_npz_row(d, i)
            if len(t) < 20: continue
            tt, y, s, inf = G.prepare(t, f, e)
            if inf < 1.6: L.append((tt, s))
    return L
def one(args):
    k, mode, D, P, rho, invert = args
    rs = np.random.default_rng(k)
    t, s = LCS[rs.integers(len(LCS))]
    if mode == 'dr4': t = np.concatenate([t, t + SHIFT + rs.uniform(-30, 30)]); s = np.concatenate([s, s])
    y = rs.normal(0, s)
    dur = G.t14_central(P, rho)
    T0 = t.min() + rs.uniform(0, P)
    if D > 0: y = y - D * G.in_transit(t, P, T0, dur)
    if invert: y = -y
    r = G.search(t, y, s, rho, dur_facs=(1.0, 0.5), min_ev=2)
    H = [1, 2, .5]
    top1 = min(abs(r['P'] / P * m - 1) for m in H) < 0.002
    topk = any(min(abs(q / P * m - 1) for m in H) < 0.002 for q, _ in r['tops'])
    nin = int(G.in_transit(t, P, T0, dur).sum())
    return dict(k=k, mode=mode, depth=D, P=P, rho=rho, invert=invert, n=len(t), med_err=float(np.median(s)),
                snr=r['snr'], n_ev=r['n_ev'], bestP=r['P'], top1=top1, topk=topk, true_nin=nin)
LCS = pool_lcs()
if __name__ == '__main__':
    out = sys.argv[1]; N = int(sys.argv[2])
    rs = np.random.default_rng(42); jobs = []
    k = 0
    for mode in ['dr3', 'dr4']:
        for D in [0.0, 0.003, 0.01, 0.03]:
            for j in range(N):
                P = float(np.exp(rs.uniform(np.log(0.5), np.log(10))))
                rho = [1.4, 10.0][j % 2]
                jobs.append((k, mode, D, P, rho, False)); k += 1
    print(len(LCS), 'noise templates;', len(jobs), 'jobs', flush=True)
    with mp.Pool(4) as p:
        R = pd.DataFrame(p.map(one, jobs, chunksize=4))
    R.to_csv(out, index=False); print('done')
