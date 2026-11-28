"""Fake-transit test with realistic Gaia DR4 look times (A5).
For each of the 200 template stars (data/templates.csv) and its GOST look times
(data/gost_transits.csv.gz):
  check: what fraction of GOST's forecast looks inside the DR3 span (to 2017-05-28) became a real
         DR3 epoch-photometry point (match within 0.005 d), and how many real points GOST missed.
  modes: dr3       = the star's real DR3 times (as inject_v1)
         dr4_shift = DR3 times + a copy shifted by 1038 +-30 d (the old approximation, inject_v1)
         dr4_gost  = the real DR3 times + GOST looks from 2017-05-28 to 2020-01-20, thinned at random
                     to the star's own measured DR3 keep fraction (so lost looks are not counted as data)
Noise: Gaussian at errors drawn from the star's own (inflated) DR3 errors. Same box search,
same depths/periods/densities and seeds as inject_v1. Depth 0 rows, searched on flipped data,
are the upside-down null that sets the SNR cutoff (identical treatment for real and null).
Writes data/check_dr3.csv and data/inject_v2.csv."""
import sys, glob, numpy as np, pandas as pd, multiprocessing as mp
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import gaiats as G
DR3_END = 2457901.5 - 2455197.5               # 2017-05-28 (DR3 end), Gaia time = BJD_TCB - 2455197.5
DR4_END = 2458868.5 - 2455197.5               # 2020-01-20 (DR4 end)
SHIFT = 1038.0
S = pd.read_csv('data/templates.csv'); GT = pd.read_csv('data/gost_transits.csv.gz')
def load(r):
    d = np.load('/tmp/dr3lc/' + r.file, allow_pickle=True)
    t, f, e = G.from_dr3_npz_row(d, r.row); tt, y, s, inf = G.prepare(t, f, e)
    return tt, s
def build():
    T, C = {}, []
    for r in S.itertuples():
        g = GT[GT.source_id == r.source_id].t.values
        if len(g) == 0: C.append(dict(source_id=r.source_id, status='unmeasured')); continue
        t, s = load(r)
        g3 = g[(g >= t.min() - 1) & (g <= DR3_END)]
        dmin = np.array([np.abs(t - x).min() for x in g3]) if len(g3) else np.array([])
        kept = int((dmin < 0.005).sum())
        extra = int(sum(np.abs(g - x).min() >= 0.005 for x in t))
        keep = kept / len(g3) if len(g3) else np.nan
        g4 = g[(g > DR3_END) & (g <= DR4_END)]
        C.append(dict(source_id=r.source_id, status='ok', g=r.phot_g_mean_mag, n_dr3=len(t), gost_dr3=len(g3), matched=kept,
                      dr3_not_in_gost=extra, keep_frac=keep, gost_after_dr3=len(g4), gost_dr4_total=int((g <= DR4_END).sum())))
        T[r.source_id] = (t, s, g4, keep)
    return T, pd.DataFrame(C)
def one(args):
    k, sid, mode, D, P, rho, invert = args
    rs = np.random.default_rng(k)
    t, s, g4, keep = TT[sid]
    if mode == 'dr4_shift':
        t = np.concatenate([t, t + SHIFT + rs.uniform(-30, 30)]); s = np.concatenate([s, s])
    elif mode == 'dr4_gost':
        add = g4[rs.random(len(g4)) < keep]
        t = np.concatenate([t, add]); s = np.concatenate([s, rs.choice(s, len(add))])
    o = np.argsort(t); t, s = t[o], s[o]
    y = rs.normal(0, s)
    dur = G.t14_central(P, rho); T0 = t.min() + rs.uniform(0, P)
    if D > 0: y = y - D * G.in_transit(t, P, T0, dur)
    if invert: y = -y
    r = G.search(t, y, s, rho, dur_facs=(1.0, 0.5), min_ev=2)
    H = [1, 2, .5]
    top1 = min(abs(r['P'] / P * m - 1) for m in H) < 0.002
    topk = any(min(abs(q / P * m - 1) for m in H) < 0.002 for q, _ in r['tops'])
    return dict(k=k, source_id=sid, mode=mode, depth=D, P=P, rho=rho, invert=invert, n=len(t), med_err=float(np.median(s)),
                snr=r['snr'], n_ev=r['n_ev'], bestP=r['P'], top1=top1, topk=topk, true_nin=int(G.in_transit(t, P, T0, dur).sum()))
TT, CHK = build()
if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    CHK.to_csv('data/check_dr3.csv', index=False); print(CHK.describe().T[['mean', '50%', 'min', 'max']], flush=True)
    sids = list(TT); rs = np.random.default_rng(42); jobs = []; k = 0
    for D in [0.0, 0.003, 0.01, 0.03]:
        for j in range(N):
            P = float(np.exp(rs.uniform(np.log(0.5), np.log(10)))); rho = [1.4, 10.0][j % 2]
            sid = sids[j % len(sids)]
            for mode in ['dr3', 'dr4_shift', 'dr4_gost']:        # same star, period, phase seed across modes
                jobs.append((k * 3 + ['dr3', 'dr4_shift', 'dr4_gost'].index(mode), sid, mode, D, P, rho, D == 0.0))
            k += 1
    print(len(TT), 'templates;', len(jobs), 'jobs', flush=True)
    with mp.Pool(4) as p: R = pd.DataFrame(p.map(one, jobs, chunksize=4))
    R.to_csv('data/inject_v2.csv', index=False); print('done')
