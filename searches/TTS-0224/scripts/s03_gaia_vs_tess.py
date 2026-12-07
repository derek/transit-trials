"""H-0192 test (rule in data/RULE_WRITTEN_FIRST.md). Gaia DR4 G epochs of source 2931066178799941888 (TIC 99146025) folded on
Gaia's own 28.09 d ephemeris (vari_planetary_transit, Heidelberg TAP) and on our TESS ephemeris (data/tess_ephemeris.json).
Gaia time = days since JD 2455197.5 (TCB); BTJD = JD - 2457000 (TDB; the ~1 min TCB-TDB offset is far below the window)."""
import json, numpy as np, pandas as pd, pyarrow.parquet as pq
from math import comb
E = pq.read_table('data/gaia_dr4_epoch_photometry_2931066178799941888.parquet').to_pandas()
G = pd.read_csv('data/gaia_vari_planetary_transit.csv').iloc[0]; T = json.load(open('data/tess_ephemeris.json'))
ok = np.isfinite(E.g_obs_time) & np.isfinite(E.g_flux) & (E.g_flux > 0)
rej = (E.transit_proc_flags.fillna(0).astype(int) != 0)
print('epochs', len(E), 'finite G', int(ok.sum()), 'nonzero proc flags', int((ok & rej).sum()))
E = E[ok].copy()
E['btjd'] = E.g_obs_time + 2455197.5 - 2457000
med = np.median(E.g_flux); E['drop_ppt'] = (1 - E.g_flux/med)*1e3
sc = 1.4826*np.median(np.abs(E.drop_ppt - np.median(E.drop_ppt)))
# 1. Gaia's own in-transit set
Pg, t0g, Dg = G.transit_period, G.transit_reference_time, G.transit_duration
phg = ((E.g_obs_time - t0g)/Pg + 0.5) % 1 - 0.5
E['gaia_in'] = np.abs(phg*Pg) <= Dg/2
# 2. TESS ephemeris propagated
P, t0, C = T['P'], T['T0_btjd'], np.array(T['cov'])
n = np.round((E.btjd - t0)/P); E['cycle'] = n.astype(int)
E['dt_tess_h'] = (E.btjd - (t0 + n*P))*24
E['eph_err_h'] = np.sqrt(C[0, 0] + n**2*C[1, 1] + 2*n*C[0, 1])*24
half_h = T['T14_d']/2*24
E['tess_in'] = np.abs(E.dt_tess_h) <= half_h + 3*E.eph_err_h
gi = E[E.gaia_in]
k = int(gi.tess_in.sum()); N = len(gi)
p_window = float(np.mean(2*(half_h + 3*E.eph_err_h)/(P*24)))
p_chance = sum(comb(N, j)*p_window**j*(1-p_window)**(N-j) for j in range(k, N+1))
need = 10 if N == 12 else int(np.ceil(0.8*N))
# supporting: all epochs TESS puts in the flat bottom vs outside
bottom = np.abs(E.dt_tess_h) <= (T['T14_d']/2 - T['T12_d'])*24
outside = np.abs(E.dt_tess_h) > half_h + 1
din = E.drop_ppt[bottom]; dout = E.drop_ppt[outside]
d_in = float(din.mean()); e_in = float(max(din.std(ddof=1)/np.sqrt(len(din)) if len(din) > 1 else sc, sc/np.sqrt(max(len(din), 1))))
res = dict(gaia_source='Gaia DR4 bulk EpochPhotometry (ESA CDN, DataLink 503)', n_epochs=int(len(E)), gaia_scatter_ppt=float(sc),
           gaia_own_in_transit=N, gaia_own_in_transit_expected=int(G.num_in_transit), gaia_own_in_transit_mean_drop_ppt=float(gi.drop_ppt.mean()),
           gaia_table_depth_ppt=float(G.transit_depth), gaia_table_duration_h=float(Dg*24),
           tess_P=P, tess_P_err=T['P_err'], tess_depth_ppt=T['fold_depth']*1e3, tess_T14_h=T['T14_d']*24,
           max_eph_err_h=float(E.eph_err_h.max()), window_half_h=float(half_h + 3*E.eph_err_h.max()), chance_per_point=p_window,
           gaia_in_on_tess_window=k, needed=need, chance_prob_k_or_more=p_chance,
           held_up=bool(k >= need),
           all_epochs_in_tess_flat_bottom=int(bottom.sum()), their_mean_drop_ppt=d_in, their_err_ppt=e_in,
           outside_mean_drop_ppt=float(dout.mean()), outside_n=int(len(dout)),
           depth_agrees_3sigma=bool(abs(d_in - T['fold_depth']*1e3) < 3*e_in),
           gaia_period_over_tess=float(Pg/P))
E[['transit_id', 'btjd', 'g_flux', 'drop_ppt', 'gaia_in', 'cycle', 'dt_tess_h', 'eph_err_h', 'tess_in']].to_csv('data/gaia_epochs_phased.csv', index=False)
json.dump(res, open('data/h0192_result.json', 'w'), indent=1); print(json.dumps(res, indent=1))
print(gi[['btjd', 'drop_ppt', 'dt_tess_h', 'tess_in']].to_string())
