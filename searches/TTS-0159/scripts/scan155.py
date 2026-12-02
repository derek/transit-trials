"""Gaia B10: which Gaia DR4 source near TIC 155486257 carries the 1.190643-d eclipses?
For each source's DR4 G snapshots: robust scatter, low outliers, and a box (BLS) period scan 0.3-5 d; then the
box depth at the TESS period 1.190643 d (and 2x) with the best phase. Usage: scan155.py OUT_JSON CSV..."""
import sys, json, numpy as np, pandas as pd
from astropy.timeseries import BoxLeastSquares
out = {}
for p in sys.argv[2:]:
    E = pd.read_csv(p); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
    sid = str(E.source_id.iloc[0]); t = E.g_obs_time.values; f = E.g_flux.values; e = E.g_flux_error.values
    med = np.median(f); y = f/med; dy = e/med
    sc = 1.4826*np.median(np.abs(y-1))
    r = dict(n=len(t), g_mag_median=float(np.median(E.g_mag)), robust_scatter_pct=100*sc, median_err_pct=100*float(np.median(dy)),
             low_3sig=int((y < 1-3*sc).sum()), high_3sig=int((y > 1+3*sc).sum()), min_drop_pct=float(100*(1-y.min())))
    bls = BoxLeastSquares(t, y, dy)
    durs = np.array([0.04, 0.06, 0.08, 0.12])
    pg = bls.power(1/np.linspace(1/5, 1/0.3, 60000), durs)
    i = np.argmax(pg.power); r['bls_best'] = dict(P=float(pg.period[i]), depth_pct=100*float(pg.depth[i]), snr=float(pg.depth_snr[i]))
    for name, P in [('tess_1.190643', 1.190643), ('tess_2.38129', 2.38129)]:
        Ps = np.linspace(P-2e-4, P+2e-4, 401)
        q = bls.power(Ps, durs)
        j = np.argmax(q.power)
        r[name] = dict(best_P=float(q.period[j]), depth_pct=100*float(q.depth[j]), depth_err_pct=100*float(q.depth_err[j]), snr=float(q.depth_snr[j]))
    out[sid] = r; print(sid, json.dumps(r), flush=True)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
