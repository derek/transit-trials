"""Count TESS-SPOC sectors per star in pool.csv (first N), keep stars with exactly one. Includes stars not in TTS-0281's pool."""
import sys, json, numpy as np, pandas as pd
from transit import data
P = pd.read_csv('data/pool.csv'); N = int(sys.argv[1])
prev = set(pd.read_csv('../TTS-0281/data/pool120.csv').tic)
P = P[~P.tic.isin(prev)].head(N)
out = {}
for tic, L, err in data.lc.lightcurves(P.tic.astype(int).tolist(), source='tess-spoc', workers=8):
    try: out[int(tic)] = len(set(np.asarray(data.load(int(tic))['s']).tolist()))
    except Exception: out[int(tic)] = None
    print(len(out), tic, out[int(tic)], flush=True)
P['n_spoc'] = P.tic.map(out)
P.to_csv('data/pool_sectors.csv', index=False)
print(P.n_spoc.value_counts(dropna=False))
