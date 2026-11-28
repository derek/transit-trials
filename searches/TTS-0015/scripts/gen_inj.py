"""Make injection lists. gen_inj.py E targets_E.csv n out.csv | gen_inj.py D targets_D.csv n out.csv"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
kind, tf, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
rng = np.random.default_rng(20261126 if kind == 'E' else 20261127)
T = pd.read_csv(tf); tics = rng.choice(T.ID.values, size=min(n * 2, len(T)), replace=False)
rows = []
for tic in tics:
    try:
        L = lc.lightcurve(int(tic), 'tess-spoc')
    except Exception:
        continue
    if 'time' not in L or len(L['time']) < 1000:
        continue
    g = (L['quality'] == 0) & np.isfinite(L['pdcsap_flux'])
    t = L['time'][g]; s = L['sector'][g]
    if kind == 'E':
        sec = rng.choice(np.unique(s)); tt = t[s == sec]
        if tt.max() - tt.min() < 10: continue
        dur = None
        for _ in range(50):   # start time must have data around it, as a real event would need to be seen
            t0 = rng.uniform(tt.min() + 1, tt.max() - 3)
            ok = all(((tt > a) & (tt < a + 0.25)).sum() > 0 for a in np.arange(t0 - 1, t0 + 2, 0.25))
            if ok: break
        if not ok: continue
        rows.append(dict(tic=int(tic), sector=int(sec), t0=t0, ti=rng.uniform(0.02, 0.15),
                         te=rng.uniform(0.08, 0.6), depth=10 ** rng.uniform(-4, -2)))
    else:
        r = T.set_index('ID').loc[tic]
        P = 10 ** rng.uniform(np.log10(0.35), np.log10(2.5))
        rho = r.rho if np.isfinite(r.rho) and r.rho > 0 else 2.0
        aR = (6.674e-8 * rho * 1.408 * (P * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
        dur = P / np.pi / aR
        dm = 10 ** rng.uniform(np.log10(5e-4), np.log10(1e-2))
        rows.append(dict(tic=int(tic), P=P, t0=t.min() + rng.uniform(0, P), dur=dur, depth_mean=dm,
                         depth_sd=dm * rng.uniform(0.3, 1.0), tail=rng.uniform(0, 2), seed=int(rng.integers(1e9))))
    if len(rows) >= n: break
pd.DataFrame(rows).to_csv(out, index=False); print(len(rows))
