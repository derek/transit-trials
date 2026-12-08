"""Shared pieces for the black-hole-pair hunt (TTS-0253): load a star's DR4 epoch astrometry, fit a plain Keplerian orbit
(from scratch, bh_gb5), fit an orbit whose Thiele-Innes constants may drift linearly (a precessing orbit), and simulate a
star around a black-hole pair with an N-body integration."""
import sys, numpy as np
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
from scipy.optimize import minimize
from scipy.integrate import solve_ivp
YR = 365.25
GN = 4 * np.pi ** 2                       # AU^3 / (Msun yr^2)

def load(path):
    import pyarrow.parquet as pq
    rows = []
    for r in pq.read_table(path).to_pylist():
        r = {k: (np.array(v, float) if isinstance(v, list) and k != 'used_by_agis_al' else v) for k, v in r.items()}
        u = np.asarray(r['used_by_agis_al'], bool)
        for k in ('scan_pos_angle', 'parallax_factor_al'):
            v = np.atleast_1d(np.asarray(r[k], float)); r[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
        r['agis_source_excess_noise'] = 0.0          # CCD errors only; rescaled to the fit below
        rows.append(r)
    return G.transits_from_epoch_astrometry(rows)

def design_drift(d, P, e, tp, t_ref):
    M = G.design(d, P, e, tp, t_ref); t = (d['t'] - t_ref)[:, None]
    return np.hstack([M, M[:, 5:9] * t])              # 5 astrometric + A B F G + their linear drifts

def lin(d, P, e, tp, t_ref, drift):
    M = design_drift(d, P, e, tp, t_ref) if drift else G.design(d, P, e, tp, t_ref)
    wg = 1 / d['sig']; Mw = M * wg[:, None]; yw = d['w'] * wg
    beta = np.linalg.lstsq(Mw, yw, rcond=None)[0]; r = yw - Mw @ beta
    return float(r @ r), beta

def best_kepler(d, n_starts=12, seed=0):
    """Plain Keplerian fit from scratch; returns (chi2, P, e, tp, t_ref, beta)."""
    b = G.fit_orbit(d, n_starts=n_starts, seed=seed)
    t_ref = float(np.mean(d['t'])); P, e = b['period'], b['e']
    # recover tp by refit of phase
    best = None
    for ph in np.linspace(0, 2 * np.pi, 24, endpoint=False):
        r = minimize(lambda x: lin(d, P * np.exp(x[0]), 0.98 / (1 + np.exp(-x[1])), x[2] * P / (2 * np.pi), t_ref, False)[0],
                     [0, np.log(e / (0.98 - e)) if 0 < e < 0.98 else -2, ph], method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-8, maxiter=800))
        if best is None or r.fun < best.fun: best = r
    Pf = P * np.exp(best.x[0]); ef = 0.98 / (1 + np.exp(-best.x[1])); tpf = best.x[2] * P / (2 * np.pi)
    chi, beta = lin(d, Pf, ef, tpf, t_ref, False)
    return dict(chi2=chi, P=Pf, e=ef, tp=tpf, t_ref=t_ref, beta=beta)

def drift_fit(d, k):
    """Same orbit family but A,B,F,G may drift linearly (4 extra numbers); re-optimise P, e, tp starting from Kepler."""
    t_ref, P0, e0, tp0 = k['t_ref'], k['P'], k['e'], k['tp']
    f = lambda x: lin(d, P0 * np.exp(x[0]), 0.98 / (1 + np.exp(-x[1])), x[2], t_ref, True)[0]
    x0 = [0, np.log(max(e0, 1e-3) / (0.98 - min(e0, 0.97))), tp0]
    best = None
    for dx in ([0, 0, 0], [0.02, 0.3, 0], [-0.02, -0.3, 0], [0, 0, 0.05 * P0], [0, 0, -0.05 * P0]):
        r = minimize(f, np.add(x0, dx), method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-8, maxiter=800))
        if best is None or r.fun < best.fun: best = r
    return float(min(best.fun, k['chi2']))

# ---------- N-body: star around a black-hole pair ----------
def _acc(x, m):
    a = np.zeros_like(x)
    for i in range(3):
        for j in range(3):
            if i != j:
                dr = x[j] - x[i]; a[i] += GN * m[j] * dr / np.linalg.norm(dr) ** 3
    return a

def triple_star_track(t_days, m_star, m1, m2, P_out_d, P_in_d, e_out=0.3, mut_incl_deg=0.0, phase_in=0.0, phase_out=0.5):
    """Position of the star about the barycentre (AU, 3-D) at times t_days (days from first epoch). Inner pair on a circle,
    star on an orbit of eccentricity e_out round the pair's centre of mass; inner plane tilted by mut_incl."""
    Mi = m1 + m2; Mt = Mi + m_star
    a_in = (GN * Mi * (P_in_d / YR) ** 2 / (4 * np.pi ** 2) * 1.0) ** (1 / 3) if False else (Mi * (P_in_d / YR) ** 2) ** (1 / 3)
    a_out = (Mt * (P_out_d / YR) ** 2) ** (1 / 3)
    # outer orbit (star relative to inner COM) at true anomaly set by phase_out
    nu = 2 * np.pi * phase_out; r = a_out * (1 - e_out ** 2) / (1 + e_out * np.cos(nu))
    vf = np.sqrt(GN * Mt / (a_out * (1 - e_out ** 2)))
    rel = np.array([r * np.cos(nu), r * np.sin(nu), 0.0]); vrel = vf * np.array([-np.sin(nu), e_out + np.cos(nu), 0.0])
    inc = np.radians(mut_incl_deg)
    Rx = np.array([[1, 0, 0], [0, np.cos(inc), -np.sin(inc)], [0, np.sin(inc), np.cos(inc)]])
    th = 2 * np.pi * phase_in; vin = np.sqrt(GN * Mi / a_in)
    p_in = Rx @ np.array([a_in * np.cos(th), a_in * np.sin(th), 0.0]); v_in = Rx @ np.array([-vin * np.sin(th), vin * np.cos(th), 0.0])
    # bodies: star, BH1, BH2 ; inner COM at origin before offsetting
    x = np.zeros((3, 3)); v = np.zeros((3, 3))
    x[1] = -m2 / Mi * p_in; x[2] = m1 / Mi * p_in; v[1] = -m2 / Mi * v_in; v[2] = m1 / Mi * v_in
    xs_c = rel * Mi / Mt; xi_c = -rel * m_star / Mt; vs_c = vrel * Mi / Mt; vi_c = -vrel * m_star / Mt
    x[0] = xs_c; v[0] = vs_c; x[1:] += xi_c; v[1:] += vi_c
    m = np.array([m_star, m1, m2])
    def f(t, y):
        xx = y[:9].reshape(3, 3); vv = y[9:].reshape(3, 3); return np.concatenate([vv.ravel(), _acc(xx, m).ravel()])
    ty = np.asarray(t_days) / YR; order = np.argsort(ty)
    sol = solve_ivp(f, (0, ty.max()), np.concatenate([x.ravel(), v.ravel()]), t_eval=ty[order], method='DOP853', rtol=1e-11, atol=1e-12)
    out = np.empty((len(ty), 3)); out[order] = sol.y[:3].T
    return out, a_in, a_out

def project(track_au, plx_mas, inc_deg, node_deg, omega_deg, psi):
    """Along-scan coordinate (mas) of a 3-D barycentric track (AU) seen at inclination/node/omega."""
    i, W, w = np.radians([inc_deg, node_deg, omega_deg])
    R = lambda a, ax: {0: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]),
                       2: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])}[ax]
    Rt = R(W, 2) @ R(i, 0) @ R(w, 2)
    p = track_au @ Rt.T * plx_mas                    # x=north, y=east (mas), z = line of sight
    return p[:, 0] * np.cos(psi) + p[:, 1] * np.sin(psi)

def local_kepler(d, k0):
    """Keplerian fit started at a known solution (for null sims: cheap)."""
    t_ref = k0['t_ref']; P0 = k0['P']
    f = lambda x: lin(d, P0 * np.exp(x[0]), 0.98 / (1 + np.exp(-x[1])), x[2], t_ref, False)[0]
    xb = [0, np.log(max(k0['e'], 1e-3) / (0.98 - min(k0['e'], 0.97))), k0['tp']]
    best = None
    for dx in ([0, 0, 0], [0.01, 0.2, 0], [-0.01, -0.2, 0], [0, 0, 0.03 * P0], [0, 0, -0.03 * P0]):
        r = minimize(f, np.add(xb, dx), method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-8, maxiter=600))
        if best is None or r.fun < best.fun: best = r
    chi, beta = lin(d, P0 * np.exp(best.x[0]), 0.98 / (1 + np.exp(-best.x[1])), best.x[2], t_ref, False)
    return dict(chi2=chi, P=P0 * np.exp(best.x[0]), e=0.98 / (1 + np.exp(-best.x[1])), tp=best.x[2], t_ref=t_ref, beta=beta)
