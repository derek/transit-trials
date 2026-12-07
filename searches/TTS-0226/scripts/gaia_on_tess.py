"""TTS-0226: for one TESS signal (tic, P, t0, dur from the search), refine the TESS rhythm from per-dip times (method of
TTS-0224/scripts/s02_tess_ephemeris.py) and check where the star's Gaia DR4 in-dip snapshots (Gaia's own rhythm, TTS-0225 data)
fall on it (method of TTS-0224/scripts/s03_gaia_vs_tess.py). Returns a dict; 'on_rhythm' = every Gaia in-dip snapshot within
half the TESS dip length + 3 x the timing error carried back (rule in data/RULE_WRITTEN_FIRST_Q0109.md)."""
import sys, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
from transit import periodic, data
from scipy.optimize import least_squares
B = '/home/user/transit-trials/searches/TTS-0225/data/'
V = pd.read_csv(B + 'vpt.csv').set_index('source_id'); E = pq.read_table(B + 'epochs.parquet').to_pandas()
E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
def trap(tt, tc, dep, T14, T12):
    x = np.abs(tt - tc); y = np.zeros_like(tt); full = x <= T14/2 - T12; y[full] = dep
    ing = (x > T14/2 - T12) & (x < T14/2); y[ing] = dep * (T14/2 - x[ing]) / T12; return 1 - y
def check(tic, *a, **k):
    try:
        return _check(tic, *a, **k)
    except Exception as e:
        return dict(tic=int(tic), on_rhythm=None, note=f'unmeasured: {type(e).__name__}: {e}')
def _check(tic, source_id, P0, T00, dur0, tesscut_dir='data/tesscut_lc'):
    with hk.loader_for_pipeline(tesscut_dir): L = data.load(int(tic))
    t, f, sd, info = periodic.prep(L, invert=False, star=data.star(int(tic), gaia=False))
    sd = float(np.median(sd)) if np.size(sd) > 1 else float(sd)
    ph = ((t - T00)/P0 + 0.5) % 1 - 0.5; dt = ph*P0; w = np.abs(dt) < min(2.5*dur0, 0.45*P0)
    lo, hi = np.array([-dur0/2, 0, dur0/4, 1e-3]), np.array([dur0/2, 0.5, 3*dur0, max(1.5*dur0, 2e-3)])
    x0 = np.clip([0, 1-np.median(f[np.abs(dt) < dur0/4]) if (np.abs(dt) < dur0/4).any() else 1e-3, dur0, dur0/6], lo + 1e-9, hi - 1e-9)
    r = least_squares(lambda p: (f[w] - trap(dt[w], p[0], p[1], p[2], p[3]))/sd, x0, bounds=(lo, hi))
    tc0, dep, T14, T12 = r.x; T12 = min(T12, T14/2); T00 = T00 + tc0
    cyc = np.round((t - T00)/P0).astype(int); rows = []
    for c in np.unique(cyc):
        tc = T00 + c*P0; m = np.abs(t - tc) < min(2*T14, 0.45*P0)
        if (np.abs(t[m] - tc) < T14/2).sum() < 3 or (np.abs(t[m]-tc) > T14/2).sum() < 4: continue
        q = least_squares(lambda p: (f[m] - p[1]*trap(t[m], p[0], dep, T14, T12))/sd, [tc, 1.0])
        J = q.jac; cv = np.linalg.pinv(J.T @ J) * max(1, 2*q.cost/max(m.sum()-2, 1))
        if np.isfinite(cv[0, 0]) and abs(q.x[0]-tc) < T14: rows.append((c, q.x[0], np.sqrt(cv[0, 0])))
    out = dict(tic=int(tic), P_search=P0, tess_depth_ppt=float(dep*1e3), T14_h=float(T14*24), n_dips_timed=len(rows))
    if len(rows) < 3: out.update(on_rhythm=None, note='fewer than 3 TESS dips timed: unmeasured'); return out
    R = np.array(rows); A = np.vstack([np.ones(len(R)), R[:, 0]]).T; W = 1/np.maximum(R[:, 2], 1e-4)**2
    cov = np.linalg.inv(A.T @ (A*W[:, None])); b = cov @ (A.T @ (W*R[:, 1])); res = R[:, 1] - A @ b
    cov *= max(1, float(np.sum(res**2*W)/max(len(R)-2, 1))); P, T0 = float(b[1]), float(b[0])
    v = V.loc[source_id]; e = E[E.source_id == source_id]
    phg = ((e.g_obs_time - v.transit_reference_time)/v.transit_period + 0.5) % 1 - 0.5
    gi = e[np.abs(phg*v.transit_period) <= v.transit_duration/2]
    bt = gi.g_obs_time.values + 2455197.5 - 2457000; n = np.round((bt - T0)/P)
    off_h = (bt - (T0 + n*P))*24; err_h = np.sqrt(cov[0, 0] + n**2*cov[1, 1] + 2*n*cov[0, 1])*24
    win = T14/2*24 + 3*err_h; inn = np.abs(off_h) <= win
    ev = np.r_[True, np.diff(np.sort(bt)) > 1.0] if len(bt) else np.array([])
    out.update(P=P, P_err=float(np.sqrt(cov[1, 1])), T0=T0, max_err_h=float(err_h.max()) if len(err_h) else None,
               gaia_in_snapshots=int(len(gi)), gaia_in_dips=int(ev.sum()), gaia_on_tess=int(inn.sum()),
               offsets_h=[round(float(x), 2) for x in off_h], window_h=[round(float(x), 2) for x in win],
               chance_per_dip=float(np.mean(2*win/(P*24))) if len(win) else None,
               on_rhythm=bool(len(gi) > 0 and inn.all() and err_h.max() < P*24/4),
               gaia_over_tess_period=float(v.transit_period/P))
    return out
