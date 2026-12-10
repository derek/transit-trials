"""Q-0114: fit Gaia DR4 epoch speeds of every Gaia transit-candidate star at Gaia's period and (where known) the TESS period.
Rule: data/RULE_WRITTEN_FIRST.md. Usage (repo root): s02_fit.py. Output data/rv_fits.csv, data/rv_summary.json"""
import json, numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.optimize import brentq
H = 'searches/TTS-0296/data/'
G, Msun, Mj, day = 6.674e-11, 1.989e30, 1.898e27, 86400
rng = np.random.default_rng(20261209)
NS = 200
JGRID = np.exp(np.linspace(np.log(0.2), np.log(60), 14))

lst = pd.read_csv('/mnt/project-files/shared-data/lists/gaia_dr4/gaia_dr4_transit.csv')
mass = pd.read_csv(H + 'gaia_dr3_mass_flame.csv').set_index('source_id').mass_flame
# TESS periods: TTS-0226 signals (by tic) -> source_id via TTS-0225 dip_counts
dc = pd.read_csv('searches/TTS-0225/data/dip_counts.csv'); sg = pd.read_csv('searches/TTS-0226/data/signals.csv')
tic2sid = dict(zip(dc.tic, dc.source_id))
tess_P = {tic2sid[t]: p for t, p in zip(sg.tic, sg.P) if t in tic2sid and np.isfinite(p)}
rv = pq.read_table(H + 'rv_all.parquet', columns=['source_id', 'obs_time_rv', 'radial_velocity', 'radial_velocity_error', 'rv_validity_flag', 'outlier_status']).to_pandas()
rv = rv[rv.rv_validity_flag.fillna(False).astype(bool) & (rv.outlier_status == 0) & rv.radial_velocity.notna() & rv.radial_velocity_error.notna()]
groups = {s: g for s, g in rv.groupby('source_id')}
nasa = pd.read_csv(H + 'nasa_gaia.csv'); nasa['sid'] = nasa.gaia_dr3_id.str.replace('Gaia DR3 ', '').astype('int64')

def fit(t, v, e, P):
    """linear LS at fixed P with jitter profiled on a grid. returns K, sigK"""
    ph = 2*np.pi*t/P; X = np.stack([np.ones_like(t), np.cos(ph), np.sin(ph)], 1)
    best = None
    for j in JGRID:
        w = 1/(e**2 + j**2); XtW = X.T*w; A = XtW @ X
        try: Ai = np.linalg.inv(A)
        except np.linalg.LinAlgError: continue
        b = Ai @ (XtW @ v); r = v - X @ b
        nll = 0.5*np.sum(w*r**2 - np.log(w))
        if best is None or nll < best[0]: best = (nll, b, Ai)
    if best is None: return np.nan, np.nan
    _, b, Ai = best; a1, b1 = b[1], b[2]; K = np.hypot(a1, b1)
    if K == 0: return 0.0, np.inf
    u = np.array([a1, b1])/K; sig = np.sqrt(u @ Ai[1:, 1:] @ u)
    return K, sig

def mass_mj(Klow, P, M1):
    if not Klow > 0: return 0.0
    fm = P*day*(Klow*1e3)**3/(2*np.pi*G)/Msun
    return brentq(lambda x: x**3/(M1+x)**2 - fm, 1e-9, 50)*Msun/Mj

def verdict_from(mj):
    return 'STAR' if mj > 80 else ('BROWN DWARF RANGE' if mj > 13 else 'NOT RULED OUT')

rows = []
for i, (sid, gp) in enumerate(zip(lst.source_id, lst.period)):
    g = groups.get(sid); M1 = mass.get(sid, np.nan); flame = bool(np.isfinite(M1))
    if not flame: M1 = 1.0
    periods = {'gaia': gp}
    if sid in tess_P: periods['tess'] = tess_P[sid]
    if g is None or len(g) < 10:
        rows.append(dict(source_id=sid, n_valid=0 if g is None else len(g), verdict='NOT MEASURED', gaia_period=gp, tess_period=tess_P.get(sid, np.nan), M1=M1, flame_mass=flame))
        continue
    g = g.sort_values('obs_time_rv'); t = g.obs_time_rv.to_numpy(float); v = g.radial_velocity.to_numpy(float); e = g.radial_velocity_error.to_numpy(float)
    r = dict(source_id=sid, n_valid=len(g), gaia_period=gp, tess_period=tess_P.get(sid, np.nan), M1=M1, flame_mass=flame, rv_span_days=float(t.max()-t.min()), rv_rms=float(v.std()), rv_med_err=float(np.median(e)))
    best_mj = -1; scr_star = np.zeros(NS, bool); scr_mj = np.zeros(NS)
    for name, P in periods.items():
        K, sK = fit(t, v, e, P); Kl = max(K - 1.96*sK, 0) if np.isfinite(K) and np.isfinite(sK) else 0.0
        mj = mass_mj(Kl, P, M1); r.update({f'K_{name}': K, f'sigK_{name}': sK, f'Klow_{name}': Kl, f'mjup_low_{name}': mj})
        best_mj = max(best_mj, mj)
        for k in range(NS):
            vs = rng.permutation(v); Ks, sKs = fit(t, vs, e, P)
            m = mass_mj(max(Ks - 1.96*sKs, 0), P, M1) if np.isfinite(Ks) and np.isfinite(sKs) else 0.0
            scr_mj[k] = max(scr_mj[k], m)
    r['mjup_low_best'] = best_mj; r['verdict'] = verdict_from(best_mj)
    r['scr_star'] = int((scr_mj > 80).sum()); r['scr_bd_or_star'] = int((scr_mj > 13).sum()); r['n_scr'] = NS
    rows.append(r)
    if i % 100 == 0: print(i, flush=True)
df = pd.DataFrame(rows); df['planet_control'] = df.source_id.isin(nasa[nasa.pl_bmassj < 13].sid)
df.to_csv(H + 'rv_fits.csv', index=False)

meas = df[df.verdict != 'NOT MEASURED']
def w(k, n):
    z = 1.96; p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return [round(c-h, 4), round(c+h, 4)]
S = dict(n_stars=len(df), n_with_any_rv=int((df.n_valid > 0).sum()), n_measured=len(meas), n_not_measured=int((df.verdict == 'NOT MEASURED').sum()),
         counts=df.verdict.value_counts().to_dict())
S['star_share_of_measured'] = [int((meas.verdict == 'STAR').sum()), len(meas), w(int((meas.verdict == 'STAR').sum()), len(meas))]
ns = int(meas.scr_star.sum()); nt = int(len(meas)*NS)
S['scrambled_star_calls'] = [ns, nt, w(ns, nt) if ns else 'under 3/%d' % nt]
nb = int(meas.scr_bd_or_star.sum()); S['scrambled_bd_or_star_calls'] = [nb, nt, w(nb, nt)]
ctl = df[df.planet_control]; ctlm = ctl[ctl.verdict != 'NOT MEASURED']
S['planet_controls_on_list'] = len(ctl); S['planet_controls_measured'] = len(ctlm)
S['planet_controls_called'] = ctlm.verdict.value_counts().to_dict()
S['planet_controls_star_ids'] = [int(x) for x in ctlm[ctlm.verdict == 'STAR'].source_id]
S['tess_period_stars'] = int(df.tess_period.notna().sum())
json.dump(S, open(H + 'rv_summary.json', 'w'), indent=1, default=str); print(json.dumps(S, indent=1, default=str))
