"""TTS-0248 step 6: how big a wobble of the star at the dip period can Gaia DR4's own position measurements (154 usable passes)
hide? Rule set before the fit: a circular orbit at P = 8.14344 d (the dip period), the 5 ordinary astrometric terms free, plus a
sinusoid in RA and Dec (4 terms). Report the amplitude's 95% upper bound; turn it into the heaviest companion not excluded (edge-on,
star 1.09 Msun, parallax 1.8725 mas); control = the same fit at 300 other periods between 5 and 12 d (the amplitude there is pure noise).
A wobble limit above 80 Jupiter masses means Gaia's positions cannot weigh the object at all (not a pass). Run from the repo root."""
import sys, json, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, 'ops/gaia-dr4/scripts'); import bh_gb5 as G
P, PLX, MS = 8.14344, 1.87254, 1.09
t = pq.read_table('searches/TTS-0248/data/gaia_dr4_epoch_astrometry.parquet').to_pylist(); rows = []
for r in t:
    r = {k: (np.array(v, float) if isinstance(v, list) and k != 'used_by_agis_al' else v) for k, v in r.items()}
    u = np.asarray(r['used_by_agis_al'], bool)
    for k in ('scan_pos_angle', 'parallax_factor_al'):
        v = np.atleast_1d(np.asarray(r[k], float)); r[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
    r['agis_source_excess_noise'] = 0.0
    rows.append(r)
d = G.transits_from_epoch_astrometry(rows); n = len(d['t'])
t0 = d['t'].mean(); tt = d['t'] - t0; s, c = np.sin(d['psi']), np.cos(d['psi'])
base = np.c_[s, c, tt*s, tt*c, d['f_al']]
def fit(period):
    ph = 2*np.pi*tt/period
    X = np.c_[base, np.cos(ph)*s, np.sin(ph)*s, np.cos(ph)*c, np.sin(ph)*c]; w = 1/d['sig']
    beta, *_ = np.linalg.lstsq(X*w[:, None], d['w']*w, rcond=None)
    cov = np.linalg.inv((X*w[:, None]).T @ (X*w[:, None]))
    res = (d['w'] - X @ beta)*w; return beta, cov, float(res @ res)
beta, cov, chi2 = fit(P); scale = max(1.0, np.sqrt(chi2/(n-9))); cov = cov*scale**2
rng = np.random.default_rng(3); dr = rng.multivariate_normal(beta[5:], cov[5:, 5:], 20000)
# amplitude of the wobble in the sky: the 2x2 (RA, Dec) cos/sin matrix's largest singular value
def amp(x):
    M = np.array([[x[0], x[1]], [x[2], x[3]]]); return np.linalg.svd(M, compute_uv=False)[0]
A = amp(beta[5:]); A95 = float(np.percentile([amp(x) for x in dr], 95))
ctrl = []
for pp in np.linspace(5, 12, 300):
    if abs(pp - P) < 0.15: continue
    b, *_ = fit(pp); ctrl.append(amp(b[5:]))
ctrl = np.array(ctrl)
def companion_mjup(a0_mas):
    """edge-on circular orbit: star wobble a0 (mas) at parallax PLX -> star's own orbit radius in AU = a0/PLX;
    total separation a (AU) from Kepler's third law; m_c = M* a_star/(a - a_star); returned in Jupiter masses"""
    from scipy.optimize import brentq
    def f(m): a = (((MS + m)*(P/365.25)**2))**(1/3); return a*m/(MS + m) - a0_mas/PLX
    return brentq(f, 1e-9, 5.0)/9.546e-4
out = dict(n_passes=int(n), chi2=chi2, dof=int(n-9), error_scale=float(scale), amplitude_mas=float(A), amplitude_95_upper_mas=A95,
           control_amplitudes_median_mas=float(np.median(ctrl)), control_95th_mas=float(np.percentile(ctrl, 95)),
           control_frac_ge_real=float((ctrl >= A).mean()), companion_limit_mjup_at_95=companion_mjup(A95),
           wobble_mas_for_companion={str(m): float(PLX*(((MS+m*9.546e-4)*(P/365.25)**2)**(1/3))*(m*9.546e-4)/(MS+m*9.546e-4)) for m in (1, 13, 80)})
json.dump(out, open('searches/TTS-0248/data/wobble_limit.json', 'w'), indent=1); print(json.dumps(out, indent=1))
