"""TTS-0248 step 3: how big a swing do Gaia DR4's own radial speeds allow at the dip period (8.14344 d)? The rule was set
before the fit (below): valid epochs = rv_validity_flag and outlier_status 0; fewer than 10 epochs = not measured; a
companion whose LOWER 95% mass bound is above 80 Jupiter masses = star; lower bound 13-80 = brown dwarf range; else not ruled out.
Fit v = c + a cos(2 pi (t-T0)/P) + b sin(...) at the DIPLO period; 95% upper bound on amplitude K from the covariance;
control: the same fit on 5,000 copies with the speeds shuffled between epochs. Edge-on (transiting) so m sin i ~ m."""
import json, numpy as np, pandas as pd
P, T0 = 8.14344, 1551.876                     # DIPLO 0.14.0 given-mode ephemeris (BTJD)
d = pd.read_parquet('data/gaia_dr4_epoch_rv.parquet')
ok = d.rv_validity_flag & (d.outlier_status == 0) & d.radial_velocity.notna()
t = d.obs_time_rv[ok].to_numpy() + 2455197.5 - 2457000.0
v = d.radial_velocity[ok].to_numpy(float); e = d.radial_velocity_error[ok].to_numpy(float)
n = len(t); assert n >= 10, 'not measured'
def fit(vv, scale=1.0):
    X = np.c_[np.ones(n), np.cos(2*np.pi*(t-T0)/P), np.sin(2*np.pi*(t-T0)/P)]; w = 1/(e*scale)**2
    A = X.T @ (X*w[:, None]); beta = np.linalg.solve(A, X.T @ (w*vv)); cov = np.linalg.inv(A)
    return beta, cov
b, cov = fit(v); chi2 = np.sum(((v - np.c_[np.ones(n), np.cos(2*np.pi*(t-T0)/P), np.sin(2*np.pi*(t-T0)/P)] @ b)/e)**2)
scale = max(1.0, np.sqrt(chi2/(n-3)))        # inflate errors if they are too small
b, cov = fit(v, scale)
K = float(np.hypot(b[1], b[2]))
# 95% upper bound on K: draw coefficients from the fit, take the 95th percentile of the amplitude
rng = np.random.default_rng(1); dr = rng.multivariate_normal(b[1:], cov[1:, 1:], 20000); Ks = np.hypot(dr[:, 0], dr[:, 1])
K_hi, K_lo = float(np.percentile(Ks, 95)), float(np.percentile(Ks, 5))
ctrl = []
for _ in range(5000):
    bb, _c = fit(rng.permutation(v), scale); ctrl.append(np.hypot(bb[1], bb[2]))
ctrl = np.array(ctrl)
Ms, Mj = 1.09, 9.5e-4     # TIC mass (Msun) from sample.csv; Jupiter in Msun
def mass_from_K(K_kms, P_d=P, Mstar=Ms):      # edge-on, m << M or solved iteratively
    from scipy.optimize import brentq
    f = lambda m: 28.4329*(m)*(P_d/365.25)**(-1/3)*(Mstar+m*Mj)**(-2/3)/1000 - K_kms   # m in Jupiter masses; K in km/s
    return brentq(f, 1e-6, 5000)
out = dict(n_epochs=int(n), error_scale=float(scale), K_kms=K, K_lo95=K_lo, K_hi95=K_hi, scatter_kms=float(v.std()), median_err_kms=float(np.median(e)),
           control_K_median=float(np.median(ctrl)), control_frac_ge_real=float((ctrl >= K).mean()),
           mass_Mjup_best=mass_from_K(K), mass_Mjup_upper95=mass_from_K(K_hi), mass_Mjup_lower95=mass_from_K(K_lo) if K_lo > 0 else 0.0,
           star_mass_msun=Ms, rule='lower95>80 star; 13-80 brown-dwarf range; else not ruled out; <10 epochs not measured')
json.dump(out, open('data/rv_limit.json', 'w'), indent=1); print(json.dumps(out, indent=1))
