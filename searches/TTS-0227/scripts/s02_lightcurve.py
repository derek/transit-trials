"""C-0009 follow-up: load TIC 372850612's light curves (SPOC 2-min via DIPLO's data.load, through lccache/shared cache)
and save time, flux, sector, centroids to data/lc.npz; print per-sector point counts."""
import numpy as np, sys
from transit import data
L = data.load(372850612)
print(type(L), list(L.keys()) if hasattr(L,'keys') else '')
good = data.good(L)
keys = [k for k in L.keys() if hasattr(L[k], '__len__') and len(L[k]) == len(L['t'])]
np.savez_compressed('searches/TTS-0227/data/lc.npz', **{k: np.asarray(L[k])[good] for k in keys})
s = np.asarray(L['sector'])[good] if 'sector' in L else None
if s is not None:
    u, c = np.unique(s, return_counts=True); print(dict(zip(u.tolist(), c.tolist())))
print('meta', getattr(L, 'meta', {}))
