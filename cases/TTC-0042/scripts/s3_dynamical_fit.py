"""TIC 271924412: do the eclipse times follow Gaia DR4's orbit once the third body's pull is included?
(exploratory, written after s1/s2; reported as such, not used as a pass/fail gate.)

Model for every eclipse time (main and second, data/sign_check/271924412.npz):
    zero points + period x cycle + cL x LTTE(t) + a1 f1(t) + a2 S(t) + a3 Cc(t)
with the outer orbit's period, eccentricity, periastron time and w FIXED at Gaia DR4's values (no free timing):
  LTTE(t) = the light-travel delay Gaia's orbit predicts for the bright star (s1, orbit.delay); the eclipsing pair,
            if it is Gaia's faint companion, moves the opposite way, cL = -M1/M2 ~ -1.16.
  f1 = nu - M + e sin nu,  S = sin 2nu + e sin nu + (e/3) sin 3nu,  Cc = cos 2nu + e cos nu + (e/3) cos 3nu
        (the quadrupole 'dynamical delay' for a near-circular inner pair, Borkovits et al. 2003, 2015:
         a1 = A (1 - 1.5 sin^2 im), hypot(a2, a3) = 0.75 A sin^2 im, A = (1/2pi)(m3/m123)(P1^2/P2)(1-e2^2)^-1.5,
         im = the tilt between the two orbits; a2, a3 mix with the unknown orientation of that tilt.)
Prediction from Gaia's masses (nss_masses m1 = bright star, m2 = companion = the pair): A in minutes.
Check: the fitted a1 and hypot(a2, a3) must be explained by ONE tilt im with the predicted A (within errors).
Null: the same model with Gaia's periastron time shifted by 1/12 ... 11/12 of an orbit (wrong phase, same shape).
    -> data/dynamical_fit.json
"""
import os, sys, json, numpy as np, pandas as pd
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(C, '../../searches/TTS-0073/scripts'))
import orbit
sys.path.insert(0, os.path.join(C, 'scripts'))
z = np.load(os.path.join(C, 'data/sign_check/271924412.npz'))
r = json.load(open(os.path.join(C, 'data/timing.json'))); pr = r['dr4_prediction']; P1 = r['P_true']
M = pd.read_csv(os.path.join(C, 'gaia_dr4/nss_masses.csv')).iloc[0]
T = np.concatenate([z['main_T'], z['second_T']]); sT = np.concatenate([z['main_sT'], z['second_sT']])
k = np.concatenate([z['main_k'], z['second_k'] + 0.5]); sec = np.concatenate([np.zeros(len(z['main_T'])), np.ones(len(z['second_T']))])
w = 1 / sT
P2, e = pr['P'], pr['e']


def anomalies(t, tp):
    Mm = np.mod(2 * np.pi * (t - tp) / P2, 2 * np.pi)
    E = orbit.kepler_E(Mm, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    d = nu - Mm; d = (d + np.pi) % (2 * np.pi) - np.pi
    return nu, d


def design(tp):
    nu, d = anomalies(T, tp)
    p = dict(pr, tp=tp)
    lt = orbit.delay(T, p) / 86400
    f1 = d + e * np.sin(nu)
    S = np.sin(2 * nu) + e * np.sin(nu) + e / 3 * np.sin(3 * nu)
    Cc = np.cos(2 * nu) + e * np.cos(nu) + e / 3 * np.cos(3 * nu)
    return np.vstack([(sec == 0).astype(float), (sec == 1).astype(float), k, lt, f1, S, Cc]).T


def fit(X):
    c, *_ = np.linalg.lstsq(X * w[:, None], T * w, rcond=None)
    ch = float(np.sum(((T - X @ c) * w) ** 2)); dof = len(T) - X.shape[1]
    sc = np.sqrt(max(ch / dof, 1)); cov = np.linalg.pinv((X * w[:, None]).T @ (X * w[:, None])) * sc ** 2
    return c, np.sqrt(np.diag(cov)), ch, dof, cov


X = design(pr['tp']); c, ce, ch, dof, cov = fit(X)
X0 = X[:, :3]; _, _, ch0, _, _ = fit(X0)
m1, m2 = float(M.m1), float(M.m2)
A_pred_min = (1 / (2 * np.pi)) * (m1 / (m1 + m2)) * (P1 ** 2 / P2) * (1 - e * e) ** -1.5 * 1440
a1, a23 = c[4] * 1440, np.hypot(c[5], c[6]) * 1440
# one tilt im must explain both: a1 = A(1 - 1.5 s), a23 = 0.75 A s, s = sin^2 im  ->  A = a1 + 2 a23, s = a23 / (0.75 A)
A_fit = a1 + 2 * a23; s_fit = a23 / (0.75 * A_fit) if A_fit > 0 else np.nan
# error on A_fit by propagation (a23 error approx from a2,a3 covariance)
J = np.zeros(len(c)); J[4] = 1
if a23 > 0:
    J[5] = 2 * c[5] / np.hypot(c[5], c[6]); J[6] = 2 * c[6] / np.hypot(c[5], c[6])
A_fit_err = float(np.sqrt(J @ cov @ J)) * 1440
null = []
for j in range(1, 12):
    Xn = design(pr['tp'] + j * P2 / 12); _, _, chn, _, _ = fit(Xn); null.append(dict(shift=j / 12, chi2=chn))
res = dict(n=len(T), dof=dof, chi2_line=ch0, chi2_gaia_model=ch, chi2r=ch / dof, rms_min=float(np.std(T - X @ c) * 1440),
           cL=float(c[3]), cL_err=float(ce[3]), cL_expected_if_pair_is_companion=-m1 / m2,
           a1_min=float(a1), a1_err_min=float(ce[4] * 1440), a2_min=float(c[5] * 1440), a3_min=float(c[6] * 1440),
           a23_min=float(a23), A_fit_min=float(A_fit), A_fit_err_min=A_fit_err, A_pred_min=float(A_pred_min),
           sin2_im=float(s_fit), im_deg=float(np.degrees(np.arcsin(np.sqrt(np.clip(s_fit, 0, 1))))) if np.isfinite(s_fit) else None,
           m1=m1, m2=m2, P1=P1, P2=P2, e2=e, wrong_phase_chi2=null, wrong_phase_chi2_min=min(x['chi2'] for x in null))
# per-eclipse residuals for the figure
res['oc'] = dict(T=T.tolist(), sec=sec.tolist(), sT_min=(sT * 1440).tolist(),
                 oc_min=((T - X0 @ fit(X0)[0]) * 1440).tolist())
tt = np.linspace(T.min() - 20, T.max() + 20, 6000)
json.dump(res, open(os.path.join(C, 'data/dynamical_fit.json'), 'w'), indent=1)
print({k_: v for k_, v in res.items() if k_ not in ('oc', 'wrong_phase_chi2')})
print([round(x['chi2']) for x in null])

# periastron time preferred by the eclipse times (Gaia's P, e, w kept): fine scan of the shift, chi2 scaled at best
sh = np.linspace(-0.25, 0.25, 501) * P2
chs = np.array([fit(design(pr['tp'] + s))[2] for s in sh])
b = int(np.argmin(chs)); s2 = chs[b] / dof
okk = sh[(chs - chs[b]) / s2 < 1]
# with the light-travel term fixed at the hypothesis-B size (-M1/M2) instead of free
Xf = design(pr['tp']); yfix = T - Xf[:, 3] * (-m1 / m2)
cfx, *_ = np.linalg.lstsq(np.delete(Xf, 3, 1) * w[:, None], yfix * w, rcond=None)
chfx = float(np.sum(((yfix - np.delete(Xf, 3, 1) @ cfx) * w) ** 2))
res.update(tp_shift_best_d=float(sh[b]), tp_shift_range_d=[float(okk.min()), float(okk.max())],
           gaia_tp_err_d=2.1069071, chi2_cL_fixed=chfx, A_fit_cL_fixed_min=float((cfx[3] + 2 * np.hypot(cfx[4], cfx[5])) * 1440),
           a1_cL_fixed_min=float(cfx[3] * 1440), a23_cL_fixed_min=float(np.hypot(cfx[4], cfx[5]) * 1440))
json.dump(res, open(os.path.join(C, 'data/dynamical_fit.json'), 'w'), indent=1)
print({k_: res[k_] for k_ in ('tp_shift_best_d', 'tp_shift_range_d', 'chi2_cL_fixed', 'A_fit_cL_fixed_min', 'a1_cL_fixed_min', 'a23_cL_fixed_min')})

# dense model curves for the figure (zero point and period removed: what O-C shows)
def design_t(tt, tp):
    global T, sec, k
    T0, s0, k0 = T, sec, k
    T, sec, k = tt, np.zeros_like(tt), np.zeros_like(tt)
    X_ = design(tp)
    T, sec, k = T0, s0, k0
    return X_
tt = np.linspace(T.min() - 15, T.max() + 15, 8000)
Xd = design_t(tt, pr['tp'])
Xd_obs = design(pr['tp'])
# O-C reference: the same zero points and period as the full model, so points and curve share one line
oc_full = (T - Xd_obs[:, :3] @ c[:3]) * 1440
res['figure'] = dict(t=tt.tolist(), model_min=((Xd[:, 3:] @ c[3:]) * 1440).tolist(),
                     ltte_expected_min=(Xd[:, 3] * (-m1 / m2) * 1440).tolist(),
                     oc_vs_model_line_min=oc_full.tolist())
json.dump(res, open(os.path.join(C, 'data/dynamical_fit.json'), 'w'), indent=1)
