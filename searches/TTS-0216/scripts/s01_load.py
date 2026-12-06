"""Load the TESS-SPOC light curves (shared cache first, via DIPLO/lccache) and save to data/lc_<tic>.npz."""
import sys, json, numpy as np
sys.path.insert(0, '../../tools')
import hunt_kit as hk
out = {}
for tic in [165428213, 53417999, 192198579]:
    lc, src = hk.load(tic)
    np.savez_compressed(f'data/lc_{tic}.npz', **{k: np.asarray(v) for k, v in lc.items()})
    t, s = lc['t'], lc['s']
    out[tic] = dict(source=src, n=int(len(t)), t0=float(np.nanmin(t)), t1=float(np.nanmax(t)), sectors=sorted(set(map(int, np.unique(s)))))
    print(tic, out[tic])
json.dump(out, open('data/lc_summary.json', 'w'), indent=1)
