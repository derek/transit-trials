"""Fit Gaia epoch RVs at the astrometric period (RULE_WRITTEN_FIRST.md). Run: python3 -I s03_fit.py"""
import csv, os, numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
leads = {r['gaia_dr4_source_id']: r for r in csv.DictReader(open(os.path.join(D, '..', '..', '..', 'docs/gaia_dr4_wobble/dr4_planet_range_leads.csv')))}
orb = pd.read_csv(os.path.join(D, 'orbits.csv'))
rvg = pd.read_csv(os.path.join(D, 'gaia_source_rv.csv')).set_index('source_id')
rng = np.random.default_rng(1)
def model(t, P, y):
    X = [np.ones_like(t)] + [f(2*np.pi*k*t/P) for k in (1, 2) for f in (np.sin, np.cos)]
    X = np.array(X).T; c, *_ = np.linalg.lstsq(X, y, rcond=None); return X, c
def kfit(t, P, y):
    X, c = model(t, P, y); tt = np.linspace(0, P, 400)
    Xg, _ = model(tt, P, np.zeros_like(tt)); Xg = np.array([np.ones_like(tt)] + [f(2*np.pi*k*tt/P) for k in (1, 2) for f in (np.sin, np.cos)]).T
    m = Xg @ c; return (m.max()-m.min())/2, X @ c
rows = []
for sid, L in leads.items():
    P = float(L['period_gaia_days']); e = float(L['eccentricity']); d = float(L['distance_pc'])
    o = orb[(orb.source_id == int(sid))]; o = o.iloc[(o.period - P).abs().argsort()[:1]]
    a0 = float(o.semi_major_axis.iloc[0]); sol = o.solution_type.iloc[0]
    kplan = 2*np.pi*(a0/1000*d*1.496e8)/(P*86400)/np.sqrt(1-e**2)   # km/s, sin i = 1
    r = dict(source_id=sid, period=P, a0_mas=a0, K_planet_kms=round(kplan, 3), gaia_gof=rvg.loc[int(sid), 'rv_renormalised_gof'])
    f = os.path.join(D, f'rv_{sid}.parquet')
    if not os.path.exists(f): r.update(n=0, label='unmeasured (no epoch speeds)'); rows.append(r); continue
    t = pd.read_parquet(f); t = t[(t.outlier_status == 0) & t.radial_velocity.notna()]
    tt = t.obs_time_rv.values.astype(float); y = t.radial_velocity.values.astype(float); err = t.radial_velocity_error.values.astype(float)
    r['n'] = len(t); r['scatter_kms'] = round(float(np.std(y)), 3); r['median_err_kms'] = round(float(np.median(err)), 3)
    if len(t) < 8: r['label'] = 'unmeasured (<8 epochs)'; rows.append(r); continue
    k, fit = kfit(tt, P, y); res = y - fit
    ks = []
    for _ in range(300):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(idx)) < 8: continue
        ks.append(kfit(tt[idx], P, (fit + res[rng.integers(0, len(y), len(y))])[idx])[0])
    sig = float(np.std(ks)); r.update(K_fit_kms=round(k, 3), K_sigma=round(sig, 3), span_d=round(float(tt.max()-tt.min()), 0))
    if k - 3*sig > max(1.0, 5*kplan): r['label'] = 'star-sized swing'
    elif k + 3*sig < 1.0: r['label'] = 'flat'
    else: r['label'] = 'unmeasured'
    rows.append(r)
out = pd.DataFrame(rows); out.to_csv(os.path.join(D, '..', 'results.csv'), index=False); print(out.to_string())
