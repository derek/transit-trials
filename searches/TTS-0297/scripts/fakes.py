"""TTS-0297: planted fakes: Gaia-depth box dips at Gaia's own rhythm (random phase) in each measured star's ZTF curve; count rule (a) recoveries."""
import numpy as np, pandas as pd, json, sys
sys.argv=['x']; src=open('/home/user/transit-trials/searches/TTS-0297/scripts/analyse.py').read().split('rows = []; null_best')[0]
exec(src)
R = pd.read_csv(H+'TTS-0297/data/ztf_result.csv'); R = R[R.status == 'measured']; out = []
for _, r in R.iterrows():
    t, f, sd = clip(*load(r.tic)); v = V.loc[int(S[S.tic == r.tic].source_id.iloc[0])]
    P, du, gd = v.transit_period, v.transit_duration, v.transit_depth/1e3; hit = 0; n = 20
    for _ in range(n):
        T0 = rng.uniform(0, P); ph = ((t - T0)/P + 0.5) % 1 - 0.5; ind = np.abs(ph*P) < du/2
        ff = f - gd*ind; dep = -(ff[ind].mean() - ff[~ind].mean()); hit += bool(ind.sum() and dep/(sd/np.sqrt(ind.sum())) >= 3 and 0.5 <= dep/gd <= 2)
    out.append((int(r.tic), hit, n))
df = pd.DataFrame(out, columns=['tic', 'found', 'planted']); df.to_csv(H+'TTS-0297/data/ztf_fakes.csv', index=False)
print(df.to_string()); print(df.found.sum(), df.planted.sum())
