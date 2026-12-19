"""Save a window of the TESS light curve (SPOC FFI via lccache, QLP otherwise) around one dip.  python get_lc.py TIC DIP_BTJD out.npz"""
import sys, os, numpy as np
sys.path.insert(0,'/home/user/transit-trials/searches/TTS-0229/scripts')
from s03_search import load_any
tic, tc = int(sys.argv[1]), float(sys.argv[2])
L, src = load_any(tic); print(tic, src, list(L.keys())[:12] if hasattr(L,'keys') else type(L))
from transit import data
g = data.good(L); t = np.asarray(L['t'])[g]; f = np.asarray(L['f'])[g]
m = np.abs(t-tc) < 3
print('points in +-3 d', m.sum(), 'median step min', np.median(np.diff(t[m]))*1440 if m.sum()>2 else None)
np.savez(sys.argv[3], t=t[m], f=f[m], src=src)
