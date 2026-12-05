"""Sensitivity: add a pure wave at 2/P (light-curve period P/2) of 1,000 / 3,000 / 10,000 ppm to each short-period star's own light curve,
random phase, and ask the s03 rule (amplitude above the 99th percentile of 300 random frequencies) whether it is seen. The start
is away from truth: the star's own wave (if any) is left in, so a big real wave raises the bar. Long-period stars are skipped."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
import s02_search as S, s03_signal as G
rng = np.random.default_rng(7); s = pd.read_csv('data/sample.csv'); rows = []
for r in s[s.period < 5].itertuples():
    L, _ = S.load(int(r.tic)); t, f = G.clean(L, None); P = float(r.period)
    nul = np.array([G.amp(t, f, x) for x in G.rand_freqs(P)]); p99 = np.percentile(nul, 99)
    for A in (1000e-6, 3000e-6, 10000e-6):
        hits = 0
        for k in range(10):
            ph = rng.uniform(0, 2*np.pi); ff = f * (1 + A * np.sin(2*np.pi*2*t/P + ph)); hits += G.amp(t, ff, 2 / P) > p99
        rows.append(dict(tic=int(r.tic), P=P, wave_ppm=A*1e6, found_of_10=int(hits), bar_ppm=p99*1e6))
d = pd.DataFrame(rows); d.to_csv('data/inject.csv', index=False); print(d.round(0).to_string())
