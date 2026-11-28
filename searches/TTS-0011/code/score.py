"""Turn measurements into pass/fail/unmeasured per test, set new-test thresholds on DEV, score."""
import json, math, sys, numpy as np, pandas as pd
from scipy.stats import fisher_exact, beta as betad
D = '/tmp/vt/data/'
def load():
    key = pd.read_csv(D + 'answer_key.csv')
    M = pd.DataFrame([json.loads(l) for l in open(D + 'measure_v1.jsonl')])
    M = M.drop(columns=['tic']).rename(columns={'P': 'P_fit', 't0': 't0_fit'})
    X = pd.read_csv(D + 'extra_tests.csv')
    import os
    G = [json.loads(l) for f in ('gaia.jsonl', 'gaia2.jsonl') if os.path.exists(D + f) for l in open(D + f)]
    G = pd.DataFrame(G).drop_duplicates('tic')
    df = key.merge(M, on='TOI', how='inner').merge(X, on='TOI', how='left').merge(G, on='tic', how='left', suffixes=('', '_g'))
    return df[df.err.isna()].copy() if 'err' in df else df

def F(x, fail, ok=True):
    """outcome from a boolean fail condition; NaN input -> unmeasured"""
    if not ok or x is None or (isinstance(x, float) and not math.isfinite(x)): return 'unmeasured'
    return 'fail' if fail(x) else 'pass'

def per_sector_stats(ps, floor=0.02):
    ps = [p for p in (ps or []) if all(isinstance(v, (int, float)) and math.isfinite(v) for v in p[1:4]) and p[2] > 0 and 0 < p[3] <= 1]
    cm = float(np.median([p[3] for p in ps])) if ps else np.nan
    if len(ps) < 3: return dict(n1_z=np.nan, n1b_chi2=np.nan, n1_n=len(ps), n1_dx=np.nan, crowd_med=cm)
    d = np.array([p[1] for p in ps]); e = np.array([p[2] for p in ps]); c = np.array([p[3] for p in ps])
    w0 = 1 / e**2; mu = np.sum(w0 * d) / np.sum(w0)
    e = np.sqrt(e**2 + (floor * abs(mu))**2); w = 1 / e**2
    mu = np.sum(w * d) / np.sum(w); chi2 = np.sum(w * (d - mu)**2) / (len(d) - 1)
    x = (1 - c) / c; dx = np.ptp(x)
    if dx < 0.02: return dict(n1_z=np.nan, n1b_chi2=chi2, n1_n=len(ps), n1_dx=dx, crowd_med=cm)
    A = np.column_stack([np.ones_like(x), x]); C = np.linalg.inv(A.T @ (A * w[:, None])); b = C @ (A.T @ (w * d))
    return dict(n1_z=b[1] / math.sqrt(C[1, 1]), n1b_chi2=chi2, n1_n=len(ps), n1_dx=dx, n1_slope=b[1], n1_icpt=b[0],
                crowd_med=cm)

RAT = (1, 2, 0.5)
def eb_match(row, tol=0.005, P=None):
    P = row.P if P is None else P
    ebs = row.eb if isinstance(row.eb, list) else None
    if ebs is None: return 'unmeasured', 'unmeasured'
    nb, tg = 'pass', 'pass'
    Gt = row.phot_g_mean_mag
    for e in ebs:
        f = e.get('frequency')
        if not f or f != f or f <= 0: continue
        Pg = 1 / f
        if not any(abs(P / Pg / k - 1) < tol for k in RAT): continue
        if e['sep'] < 2: tg = 'fail'
        else:
            Gn = e.get('phot_g_mean_mag')
            dep = row.depth if row.depth == row.depth else row.depth_ppm_toi * 1e-6
            if Gn == Gn and Gt == Gt and dep <= 10 ** (-0.4 * (Gn - Gt)): nb = 'fail'
    return nb, tg

def rv_scatter(row):
    if row.get('rv_method_used') == 1 and row.radial_velocity_error == row.radial_velocity_error and row.rv_nb_transits == row.rv_nb_transits:
        return row.radial_velocity_error * math.sqrt(2 * row.rv_nb_transits / math.pi)
    return np.nan

def outcomes(df):
    S = pd.DataFrame([per_sector_stats(p) for p in df.per_sector], index=df.index); df = pd.concat([df, S], axis=1)
    o = pd.DataFrame(index=df.index)
    o['E_snr'] = [F(v, lambda x: x < 7) for v in df.snr]
    o['E_oddeven'] = [F(v, lambda x: x >= 3) for v in df.oe_sig_scatter]
    o['E_sec05'] = [F(v, lambda x: x >= 3) for v in df.sec05_sig]
    o['E_sec_any'] = [F(v, lambda x: x >= 5) for v in df.sec_best_sig]
    o['E_oot'] = [F(v, lambda x: x >= 3) for v in df.oot_chi2]
    o['E_single'] = [F(v, lambda x: x >= 0.3) for v in df.max_ev_frac]
    o['E_dmm'] = [F(v, lambda x: x <= 0.5) for v in df.dmm]
    o['E_seasons'] = ['unmeasured' if not isinstance(s, list) or len(s) < 2 else ('fail' if min(s) <= 2 else 'pass') for s in df.season_snr]
    o['E_ntr'] = [F(v, lambda x: x < 3) for v in df.ntr]
    o['E_size8'] = [F(v, lambda x: x >= 8) for v in df.rp_re]
    o['E_size_leo'] = [F(v, lambda x: x >= 22.4) for v in df.rp_re]
    o['E_duration'] = [F(v, lambda x: not (0.25 < x < 2)) for v in df.dur_ratio]
    o['E_vshape'] = [F(v, lambda x: x < 0.5) for v in df.shape_edge_over_cen]
    o['E_centroid'] = [F(v, lambda x: x >= 3) for v in df.cen_sig]
    o['E_spoc_centroid'] = [F(v, lambda x: x >= 3) for v in df.spoc_cen_sig]
    o['E_spoc_ghost'] = [F(v, lambda x: x > 4) for v in df.spoc_ghost]
    o['E_spoc_oddeven'] = [F(v, lambda x: x > 5) for v in df.spoc_oe]
    o['E_spoc_secondary'] = [F(v, lambda x: x > 7.1) for v in df.spoc_ws_maxmes]
    o['E_ephem_match'] = ['fail' if v is True else 'pass' for v in df.ephem_match]
    m = [eb_match(r) for _, r in df.iterrows()]
    o['N2a_gaia_eb_neighbour'] = [a for a, b in m]; o['N2b_gaia_eb_target'] = [b for a, b in m]
    o['N3a_gaia_rv_katz'] = ['unmeasured' if not (r.rv_chisq_pvalue == r.rv_chisq_pvalue and r.rv_renormalised_gof == r.rv_renormalised_gof)
                             else ('fail' if (r.rv_chisq_pvalue < 0.01 and r.rv_renormalised_gof > 4 and r.rv_nb_transits >= 10) else 'pass')
                             for _, r in df.iterrows()]
    o['N4a_ruwe_1p4'] = [F(v, lambda x: x > 1.4) for v in df.ruwe]
    df['rv_scatter'] = [rv_scatter(r) for _, r in df.iterrows()]
    aR = df.aR; M2 = df.ell_amp / (1.3 * (1 / aR)**3) * df.Ms.where(df.Ms > 0, df.Rs)
    df['ell_z'] = df.ell_amp / df.ell_err; df['ell_M2'] = M2
    return df, o

CONT = {  # new tests with a dev-set threshold: stat column, direction (fail if stat > cut)
    'N1_crowding_slope': 'n1_z', 'N1b_sector_depth_scatter': 'n1b_chi2', 'N3b_gaia_rv_scatter': 'rv_scatter',
    'N4b_ruwe': 'ruwe', 'N4c_ipd_multi_peak': 'ipd_frac_multi_peak', 'N4d_ipd_harmonic': 'ipd_gof_harmonic_amplitude',
    'N5_ellipsoidal_mass': 'ell_z'}
def dev_threshold(v_planets, budget=0.02):
    v = np.sort(np.asarray(v_planets, float)); v = v[np.isfinite(v)]
    if len(v) < 20: return np.nan
    k = int(math.floor(budget * len(v)))      # allow at most k planets above the cut
    return float(v[len(v) - 1 - k])           # fail if stat > this value
def apply_cont(df, o, thr):
    for name, col in CONT.items():
        c = thr[name]
        if name == 'N5_ellipsoidal_mass':
            o[name] = ['unmeasured' if not (z == z) else ('fail' if (z > c and m2 > 0.08) else 'pass') for z, m2 in zip(df.ell_z, df.ell_M2)]
        else:
            o[name] = [F(v, lambda x: x > c) for v in df[col]]
    return o

LOSSY = ['E_single', 'E_oot', 'E_centroid', 'E_vshape']   # post hoc: the four established tests losing > 9% of dev planets
ESTABLISHED = ['E_snr', 'E_oddeven', 'E_sec05', 'E_sec_any', 'E_oot', 'E_single', 'E_dmm', 'E_seasons', 'E_ntr', 'E_size_leo',
               'E_duration', 'E_vshape', 'E_centroid', 'E_spoc_centroid', 'E_spoc_ghost', 'E_spoc_oddeven', 'E_spoc_secondary', 'E_ephem_match']
def ci(k, n):
    if n == 0: return (np.nan, np.nan)
    lo = betad.ppf(0.025, k, n - k + 1) if k > 0 else 0.0; hi = betad.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return lo, hi
