"""TTS-0293 step 3: does 4.09 d survive once a Keplerian (slow, eccentric) orbit is fitted? Slow part = Keplerian with (P,e,Tp) fixed at the best fit, gamma,Kcos w,Ksin w refitted;
rest of the rules as step 1 (fast part, windows, fakes).
Rules fixed before the run (see ../PREDICTION.md):
 - visits: rv_validity_flag true, outlier_status 0 (same as TTS-0290/0287), 43 visits.
 - slow part: (a) none, (b) polynomial degree 2/3/4/5 in time, (c) one long sinusoid (+2nd harmonic) with period 800-8000 d.
 - fast part: one sinusoid, period 1.5-300 d, 4000 log-spaced frequencies; 4.09 d window = +-3%.
 - null: parametric fakes = fitted slow model + Gaussian noise at the quoted errors (version 1) or at errors inflated
   until the slow-only fit has chi2/dof = 1 (version 2, the conservative one). Each fake gets the same slow refit and
   the same full scan; p = (1+#fakes with max dchi2 >= observed)/(1+N). 'window' = best inside +-3% of 4.09 d; 'blind' = best anywhere.
"""
import sys, json, numpy as np
sys.path.insert(0, 'scripts'); from kep import basis
rng = np.random.default_rng(293)
SID = sys.argv[1] if len(sys.argv) > 1 else '1937497512876953472'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'data/rv_period_kepler.json'
NFAKE = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
import csv
rows = [r for r in csv.DictReader(open(f'../TTS-0290/data/rv/{SID}.csv')) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan', '')]
t = np.array([float(r['obs_time_rv']) for r in rows]); y = np.array([float(r['radial_velocity']) for r in rows]); e = np.array([float(r['radial_velocity_error']) for r in rows])
o = np.argsort(t); t, y, e = t[o], y[o], e[o]
n = len(t); tc = (t - t.mean()) / (t.max() - t.min())
w = 1 / e ** 2
freqs = np.exp(np.linspace(np.log(1 / 300), np.log(1 / 1.5), 4000)); P0 = 4.092
win = (freqs > 1 / (P0 * 1.03)) & (freqs < 1 / (P0 * 0.97))

KEP = {'kep_free': (1807.0, 0.97, 1823.5), 'kep_e06': (1891.9, 0.6, 1815.8)}
def slow_basis(kind):
    if kind.startswith('kep'):
        P, e, Tp = KEP[kind]; return basis(t, P, e, Tp)
    if kind == 'none': return np.ones((n, 1))
    if kind.startswith('poly'):
        d = int(kind[4:]); return np.column_stack([tc ** k for k in range(d + 1)])
    raise ValueError

def lsq(X, y, w):
    A = X.T @ (w[:, None] * X); b = X.T @ (w * y); beta = np.linalg.solve(A, b); return beta, X @ beta

def scan_matrices(S):
    """Frisch-Waugh: project the slow basis out of sin/cos columns, return G (nf,2,n) and Q (nf,2,2)."""
    W = np.diag(w); Pm = np.eye(n) - S @ np.linalg.solve(S.T @ W @ S, S.T @ W)
    G = np.empty((len(freqs), 2, n)); Q = np.empty((len(freqs), 2, 2))
    for i, f in enumerate(freqs):
        C = Pm @ np.column_stack([np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)])
        Qf = C.T @ W @ C; Q[i] = Qf
        G[i] = np.linalg.solve(Qf + 1e-12 * np.eye(2), C.T @ W)
    return G, Q, Pm

def dchi_all(G, Q, Y):
    """Y (m,n) -> (m, nf) drop in chi2 from adding a sinusoid at each frequency, slow part already fitted."""
    B = np.einsum('fkn,mn->mfk', G, Y); return np.einsum('mfk,fkl,mfl->mf', B, Q, B)

def chi2(X, y, w):
    beta, fit = lsq(X, y, w); return float((w * (y - fit) ** 2).sum()), fit

res = {'star': SID, 'n_visits': int(n), 'span_d': float(t.max() - t.min()), 'models': {}}
slow_kinds = list(KEP)
for kind in slow_kinds:
    S = slow_basis(kind); c0, fit0 = chi2(S, y, w); dof = n - S.shape[1]
    G, Q, Pm = scan_matrices(S)
    obs = dchi_all(G, Q, y[None, :])[0]
    k = int(obs.argmax()); kw = int(np.where(win)[0][obs[win].argmax()])
    # fake sets
    out = {'slow_params': int(S.shape[1]), 'chi2_slow_only': round(c0, 1), 'dof': int(dof), 'best_period': round(1 / freqs[k], 3), 'best_dchi2': round(float(obs[k]), 1),
           'window_period': round(1 / freqs[kw], 3), 'window_dchi2': round(float(obs[kw]), 1)}
    # amplitude at the window peak
    f = freqs[kw]; X = np.column_stack([S, np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)]); beta, fitf = lsq(X, y, w)
    out['window_K_kms'] = round(float(np.hypot(beta[-2], beta[-1])), 2); out['chi2_with_window_sine'] = round(float((w * (y - fitf) ** 2).sum()), 1)
    top = np.argsort(obs)[::-1]; peaks = []
    for i in top:
        if all(abs(np.log(freqs[i] / freqs[j])) > 0.01 for j in peaks):
            peaks.append(i)
        if len(peaks) == 8: break
    out['top_peaks'] = [(round(1 / freqs[i], 3), round(float(obs[i]), 1)) for i in peaks]
    for ver, scale in (('quoted_errors', 1.0), ('inflated_errors', max(1.0, np.sqrt(c0 / dof)))):
        sig = e * scale; fakes = fit0[None, :] + rng.normal(size=(NFAKE, n)) * sig[None, :]
        D = np.empty((NFAKE, len(freqs)))
        # refit slow part for every fake, then scan (slow refit is linear: apply the weighted projection)
        for s in range(0, NFAKE, 250):
            D[s:s + 250] = dchi_all(G, Q, fakes[s:s + 250])
        # note: when errors are inflated the chi2 drop must be measured in the inflated metric
        D = D / scale ** 2 if scale != 1 else D
        obs_s = obs / scale ** 2
        mx = D.max(1); mw = D[:, win].max(1)
        out[ver] = {'scale': round(float(scale), 2), 'p_blind': round((1 + (mx >= obs_s.max()).sum()) / (1 + NFAKE), 4), 'p_window': round((1 + (mw >= obs_s[win].max()).sum()) / (1 + NFAKE), 4)}
    res['models'][kind] = out
    print(kind, json.dumps(out)[:900], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
