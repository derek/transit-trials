"""GB5 of the Gaia DR4 black hole search (Search 4): our own orbit refit of DR4 epoch astrometry.
Pre-registered in discovery-gaia-dr4/blackholes/prereg_bh_v1.yaml (GB5 text) and addendum v1.
Written 2026-11-28, before any DR4 data exist; self-tested on fake data (test_bh_gb5.py).

Data (DR4 epoch_astrometry, draft data model June 2026, section 3.1): one row per source and
field-of-view transit with per-CCD arrays obs_time_tcb (ns since J2010.0 TCB), centroid_pos_al
(local-plane along-scan coordinate w, mas), centroid_pos_error_al (mas), used_by_agis_al, plus
scan_pos_angle (psi) and parallax_factor_al. `transits_from_epoch_astrometry` turns that into one
along-scan point per transit (weighted mean of the CCDs AGIS used; error includes the unscaled
agis_source_excess_noise as the data model says, so AGIS weights are reproduced).

Model of the along-scan position (mas), t in days from the reference epoch t_ref:
  w = (da + pma*t) sin(psi) + (dd + pmd*t) cos(psi) + plx * f_al
      + (B X + G Y) sin(psi) + (A X + F Y) cos(psi)
  X = cos E - e,  Y = sqrt(1-e^2) sin E,  E from Kepler's equation with M = 2 pi (t - Tp) / P.
For fixed (P, e, Tp) the model is linear in the 9 others (5 astrometric + Thiele-Innes A, B, F, G).

Fit, from scratch (never from DPAC's solution, AGENTS.md hold-out rule):
  1. circular-orbit periodogram on a fixed frequency grid (10 d to 1.5 x baseline), linear at each
     frequency; 2. non-linear refinement of (log P, sqrt(e)cos w, sqrt(e)sin w-type phase) from the
     best periodogram peaks AND from 20 random starting periods (seeded); best chi2 wins;
  3. covariance from the numerical Jacobian of all 12 parameters; fM lower 2-sigma bound by Monte
     Carlo (4000 draws, the same recipe as the DR3 rehearsal: 2.275th percentile).
Null: the 5-parameter single-star fit's per-transit residuals are shuffled among transits (time
stamps shuffled; scan geometry kept), added back, and the whole fit is redone. GB5 needs the real
improvement dchi2 (single-star chi2 - orbit chi2) to beat every shuffled copy (n_shuffle, 200).
Jackknife: each calendar year (TCB) left out in turn, refit from scratch; minimum fM bound kept.
Output dict matches what bh_gates.gates() reads as s['refit'].
"""
import numpy as np
from scipy.optimize import minimize

YR = 365.25
J2010_JD = 2455197.5          # J2010.0 TCB as Julian date (obs_time_tcb zero point)
DR4_END = 3679.0              # 2020-01-28 (end of DR4 data) in days since J2010.0


# ---------- data ----------
def transits_from_epoch_astrometry(rows):
    """rows: iterable of dicts (one per transit) with DR4 epoch_astrometry fields.
    Returns dict of arrays t (days since J2010.0, barycentric), psi (rad), f_al, w (mas), sig (mas)."""
    out = {k: [] for k in ('t', 'psi', 'f_al', 'w', 'sig')}
    for r in rows:
        used = np.asarray(r['used_by_agis_al'], bool)
        w = np.asarray(r['centroid_pos_al'], float); e = np.asarray(r['centroid_pos_error_al'], float)
        tt = np.asarray(r['obs_time_tcb'], float)
        ok = used & np.isfinite(w) & np.isfinite(e) & (e > 0) & np.isfinite(tt)
        if ok.sum() == 0:
            continue
        exs = float(r.get('agis_source_excess_noise') or 0.0)
        s2 = e[ok] ** 2 + exs ** 2
        wt = 1 / s2
        out['w'].append(np.sum(w[ok] * wt) / wt.sum())
        out['sig'].append(np.sqrt(1 / wt.sum()))
        tb = (np.mean(tt[ok]) + float(r.get('obs_time_bary_corr') or 0.0)) / 86400e9
        out['t'].append(tb)
        out['psi'].append(np.radians(float(r['scan_pos_angle'])))
        out['f_al'].append(float(r['parallax_factor_al']))
    return {k: np.asarray(v, float) for k, v in out.items()}


# ---------- model ----------
def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(30):
        d = (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        E -= d
        if np.max(np.abs(d)) < 1e-12:
            break
    return E


def design(d, P=None, e=0.0, tp=0.0, t_ref=0.0):
    t = d['t'] - t_ref; s, c = np.sin(d['psi']), np.cos(d['psi'])
    cols = [s, c, s * t, c * t, d['f_al']]
    if P is not None:
        E = kepler_E(2 * np.pi * (t - tp) / P, e)
        X = np.cos(E) - e; Y = np.sqrt(1 - e * e) * np.sin(E)
        cols += [c * X, s * X, c * Y, s * Y]        # A, B, F, G
    return np.vstack(cols).T


def lin_fit(d, P=None, e=0.0, tp=0.0, t_ref=0.0):
    M = design(d, P, e, tp, t_ref); wgt = 1 / d['sig']
    Mw = M * wgt[:, None]; yw = d['w'] * wgt
    beta, *_ = np.linalg.lstsq(Mw, yw, rcond=None)
    r = yw - Mw @ beta
    return float(r @ r), beta


def _unpack(x):
    P = np.exp(x[0]); e = 0.98 / (1 + np.exp(-x[1])); ph = x[2]
    return P, e, ph


def _chi2_nl(x, d, t_ref):
    P, e, ph = _unpack(x)
    return lin_fit(d, P, e, ph * P / (2 * np.pi), t_ref)[0]


def fM_from(A, B, F, G, plx, P):
    u = (A * A + B * B + F * F + G * G) / 2; v = A * G - B * F
    a0 = np.sqrt(u + np.sqrt(np.maximum(u * u - v * v, 0)))
    return (a0 / plx) ** 3 / (P / YR) ** 2, a0


def fit_orbit(d, n_starts=20, seed=0, pmin=10.0, n_peaks=3):
    """Fit from scratch. Returns dict(period, period_err, e, A,B,F,G, plx, a0, fM, fM_lo2s, chi2, chi2_single, dchi2)."""
    rng = np.random.default_rng(seed)
    t_ref = float(np.mean(d['t'])); T = np.ptp(d['t']); pmax = 1.5 * T
    chi0, _ = lin_fit(d, None, t_ref=t_ref)
    # 1. circular periodogram (two phases = cos/sin columns: X=cos, Y=sin with e=0, tp=0)
    freqs = np.arange(1 / pmax, 1 / pmin, 1 / (8 * T))
    chis = np.array([lin_fit(d, 1 / f, 0.0, 0.0, t_ref)[0] for f in freqs])
    order = np.argsort(chis)
    peaks = []
    for i in order:
        if all(abs(freqs[i] - freqs[j]) > 2 / T for j in peaks):
            peaks.append(i)
        if len(peaks) >= n_peaks:
            break
    starts = [np.log(1 / freqs[i]) for i in peaks]
    starts += list(rng.uniform(np.log(pmin), np.log(pmax), n_starts))   # 20 random starting periods
    best = None
    for k, lp in enumerate(starts):
        peak = k < len(peaks)               # periodogram peaks get two eccentricity starts and more steps
        for e0 in ((-2.0, 0.0) if peak else (-1.0,)):     # e ~ 0.11, 0.49; random starts e ~ 0.26
            x0 = np.array([lp, e0, rng.uniform(0, 2 * np.pi)])
            r = minimize(_chi2_nl, x0, args=(d, t_ref), method='Nelder-Mead',
                         options=dict(xatol=1e-7, fatol=1e-6, maxiter=1500 if peak else 400))
            if best is None or r.fun < best.fun:
                best = r
    P, e, ph = _unpack(best.x); tp = ph * P / (2 * np.pi)
    chi2, beta = lin_fit(d, P, e, tp, t_ref)
    # 3. covariance of all 12 parameters from the numerical Jacobian
    def model(p):
        return design(d, p[0], p[1], p[2], t_ref) @ p[3:]
    p0 = np.concatenate([[P, e, tp], beta]); J = np.empty((len(d['t']), len(p0)))
    for j in range(len(p0)):
        h = max(abs(p0[j]) * 1e-6, 1e-7) if j != 0 else P * 1e-6
        if j == 1:
            h = 1e-5
        pp, pm = p0.copy(), p0.copy(); pp[j] += h; pm[j] -= h
        if j == 1:
            pm[j] = max(pm[j], 0.0)
        J[:, j] = (model(pp) - model(pm)) / (pp[j] - pm[j])
    Jw = J / d['sig'][:, None]
    red = max(chi2 / max(len(d['t']) - 12, 1), 1.0)       # inflate if the fit is poor, never shrink
    try:
        cov = np.linalg.pinv(Jw.T @ Jw) * red
    except np.linalg.LinAlgError:
        cov = np.full((12, 12), np.nan)
    A, B, F, G = beta[5:9]; plx = beta[4]
    fM, a0 = fM_from(A, B, F, G, plx, P)
    # p0 layout: 0 P, 1 e, 2 tp, 3 da, 4 dd, 5 pma, 6 pmd, 7 plx, 8 A, 9 B, 10 F, 11 G
    idx = [0, 7, 8, 9, 10, 11]
    sub = cov[np.ix_(idx, idx)]
    fM_lo = np.nan
    if np.all(np.isfinite(sub)):
        draws = np.random.default_rng(1).multivariate_normal(p0[idx], sub, 4000, check_valid='ignore')
        Pd, pl, Ad, Bd, Fd, Gd = draws.T
        good = (pl > 0) & (Pd > 0)
        fd = np.where(good, fM_from(Ad, Bd, Fd, Gd, np.where(good, pl, 1), np.where(good, Pd, 1))[0], 0.0)
        fM_lo = float(np.percentile(fd, 2.275))
    return dict(period=float(P), period_err=float(np.sqrt(cov[0, 0])) if np.isfinite(cov[0, 0]) else np.nan,
                e=float(e), A=float(A), B=float(B), F=float(F), G=float(G), plx=float(plx), a0=float(a0),
                fM=float(fM), fM_lo2s=fM_lo, chi2=float(chi2), chi2_single=float(chi0), dchi2=float(chi0 - chi2))


def shuffled_copy(d, rng):
    """Single-star fit; its per-transit residuals shuffled among transits, added back. Keeps scan geometry."""
    t_ref = float(np.mean(d['t']))
    _, beta = lin_fit(d, None, t_ref=t_ref)
    m = design(d, None, t_ref=t_ref) @ beta
    idx = rng.permutation(len(m))
    r = (d['w'] - m) / d['sig']
    c = dict(d); c['w'] = m + r[idx] * d['sig']
    return c


def calendar_year(t_days_j2010):
    return np.floor(2010.0 + t_days_j2010 / YR).astype(int)


def _dchi2_job(c, n_starts, seed):
    return fit_orbit(c, n_starts=n_starts, seed=seed)['dchi2']


def refit(d, n_shuffle=200, n_starts=20, seed=20261202, jackknife=True, processes=4):
    """Full GB5 numbers for bh_gates.gates(s['refit'])."""
    rng = np.random.default_rng(seed)
    best = fit_orbit(d, n_starts=n_starts, seed=seed)
    copies = [shuffled_copy(d, rng) for _ in range(n_shuffle)]
    jobs = [(c, n_starts, seed + i + 1) for i, c in enumerate(copies)]
    if processes and processes > 1:
        from multiprocessing import Pool
        with Pool(processes) as p:
            sh = p.starmap(_dchi2_job, jobs)
    else:
        sh = [_dchi2_job(*j) for j in jobs]
    jk = []
    if jackknife:
        yrs = calendar_year(d['t'])
        for y in np.unique(yrs):
            keep = yrs != y
            if keep.sum() < 20:
                jk.append(np.nan); continue
            dj = {k: v[keep] for k, v in d.items()}
            jk.append(fit_orbit(dj, n_starts=n_starts, seed=seed + 1000 + int(y))['fM_lo2s'])
    jkmin = float(np.min(jk)) if len(jk) and np.all(np.isfinite(jk)) else np.nan   # any failed year = unmeasured
    best.update(n_shuffle=len(sh), shuffle_max_dchi2=float(np.max(sh)) if sh else np.nan,
                jackknife_min_fM_lo2s=jkmin, jackknife_years=len(jk))
    return best


# ---------- fake data for self-tests ----------
def fake_star(times, P=185.6, e=0.45, a0=3.3, plx=2.08, inc_deg=126.0, Omega_deg=97.0, omega_deg=12.0,
              sig=0.15, seed=0, orbit=True):
    """Along-scan points at given times (days since J2010.0) with random scan angles and a simple
    Earth-orbit parallax factor. Default orbit = BH1-like (El-Badry+2023): P 185.6 d, a0 ~3.3 mas, plx 2.08."""
    rng = np.random.default_rng(seed); t = np.asarray(times, float); n = len(t)
    psi = rng.uniform(0, 2 * np.pi, n)
    lam = 2 * np.pi * (t - 80) / YR
    pa, pd = np.sin(lam), 0.6 * np.cos(lam)
    f_al = pa * np.sin(psi) + pd * np.cos(psi)
    d = dict(t=t, psi=psi, f_al=f_al, sig=np.full(n, sig))
    i, W, w = np.radians([inc_deg, Omega_deg, omega_deg])
    A = a0 * (np.cos(w) * np.cos(W) - np.sin(w) * np.sin(W) * np.cos(i))
    B = a0 * (np.cos(w) * np.sin(W) + np.sin(w) * np.cos(W) * np.cos(i))
    F = -a0 * (np.sin(w) * np.cos(W) + np.cos(w) * np.sin(W) * np.cos(i))
    G = -a0 * (np.sin(w) * np.sin(W) - np.cos(w) * np.cos(W) * np.cos(i))
    t_ref = float(np.mean(t))
    pars = np.array([0.3, -0.2, -7.7 / YR, -25.8 / YR, plx])
    if orbit:
        M = design(d, P, e, 33.0, t_ref); pars = np.concatenate([pars, [A, B, F, G]])
    else:
        M = design(d, None, t_ref=t_ref)
    d['w'] = M @ pars + rng.normal(0, sig, n)
    truth = dict(P=P, e=e, A=A, B=B, F=F, G=G, plx=plx, fM=fM_from(A, B, F, G, plx, P)[0] if orbit else 0.0)
    return d, truth
