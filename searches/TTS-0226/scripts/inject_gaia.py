"""TTS-0226: fake dips the size Gaia lists for each star (Gaia's own transit_depth), planted at a random period (log-uniform
0.5-30 d), impact parameter 0-0.7, in that star's own TESS light curve; the unchanged DIPLO periodic.search looks for them.
Answers "would TESS have seen a dip this deep at another rhythm?" for these 40 stars. Strongest peak within 1% of P (or 1/2, 2x)
is kept with its SDE; "found" = above the sample's upside-down cutoff, decided in analysis.  python3 inject_gaia.py K N NPER SEED"""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
import numpy as np, pandas as pd
import gates
from transit import data, periodic, inject
from transit.outcome import jsonable
K, N, NPER, SEED = map(int, sys.argv[1:5])
CAL = gates.load('periodic_gates', 10)
S = pd.read_csv('sample.csv'); V = pd.read_csv('/home/user/transit-trials/searches/TTS-0225/data/vpt.csv').set_index('source_id')
rows = S.iloc[K::N]; rng = np.random.default_rng(SEED * 100 + K)
os.makedirs('run', exist_ok=True); out = open(f'run/inject_gaia_{K}.jsonl', 'a')
for _, s in rows.iterrows():
    for j in range(NPER):
        try:
            with hk.loader_for_pipeline('data/tesscut_lc'): L = data.load(int(s.tic))
            st = data.star(int(s.tic), gaia=False)
            rs = st.get('rad') or 1.0; ms = st.get('mass') or 1.0
            rs = rs if np.isfinite(rs) else 1.0; ms = ms if np.isfinite(ms) else 1.0
            dep = V.loc[s.source_id].transit_depth / 1e3
            P = float(np.exp(rng.uniform(np.log(0.5), np.log(30.0)))); b = float(rng.uniform(0, 0.7))
            a_rs = (6.674e-11 * ms * 1.989e30 * (P * 86400) ** 2 / (4 * np.pi ** 2)) ** (1 / 3) / (rs * 6.957e8)
            rp_rs = float(np.sqrt(dep * 1.1)); t0 = float(rng.uniform(L['t'][0], L['t'][0] + P))
            L2 = inject.transit(L, P=P, t0=t0, rp_rs=rp_rs, a_rs=a_rs, b=b)
            r = periodic.search(L2, st); hit = None
            for p in sorted(r.get('peaks', []), key=lambda p: -p['sde']):
                if any(abs(p['P'] / (P * f) - 1) < 0.01 for f in (0.5, 1, 2)): hit = p; break
            row = dict(tic=int(s.tic), gaia=s.gaia, gaia_depth_ppt=dep * 1e3, P=P, b=b, a_rs=a_rs, matched=hit is not None,
                       sde=hit['sde'] if hit else None)
        except Exception as e:
            row = dict(tic=int(s.tic), error=f'{type(e).__name__}: {e}')
        out.write(json.dumps(jsonable(row)) + '\n'); out.flush(); print(K, s.tic, row.get('matched'), flush=True)
