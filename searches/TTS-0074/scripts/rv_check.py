"""Independent check for NLTT 51361 (LP 107-25, TIC 427240420): do the third star's own speeds,
measured from spectra in 2013 and 2016 by Irwin et al. 2018 (AJ 156, 140, table 3, column v3), follow
the outer orbit that our TESS eclipse timing (2019-2024) gives?

The timing orbit says where the eclipsing pair is along our line of sight at any time; its speed is
the time derivative. The third star moves the opposite way, faster by m12/m3. So
v3(t) = gamma - k * v12(t), with k = m12/m3. Only gamma and k are fitted to the 7 speeds; the period,
shape and timing of the orbit are held at the TESS values. A good match with k > 0 and a sensible
third-star mass is a pass; k < 0 (the third star moving the same way as the pair) would mean the
speeds do not follow this orbit. The orbit is also re-fitted 400 times from the TESS errors
(period, size, shape, timing) to show how much the prediction 3 to 6 years earlier depends on them.
-> data/rv_check.json
"""
import json, numpy as np
from fit_ltte import ltte
HERE = __file__.rsplit('/scripts/', 1)[0]
F = json.load(open(f'{HERE}/data/final_fit.json'))['427240420']
C_AU_DAY = 173.1446; AU_DAY_KMS = 1731.46
# Irwin et al. 2018 table 3, LP 107-25: BJD_TDB and tertiary velocity v3 (km/s); errors ~1.6 km/s (their section 5.3)
BJD = np.array([2456560.6761, 2456573.7180, 2456574.7155, 2456575.7592, 2456576.7053, 2456578.6669, 2457583.9030])
V3 = np.array([-9.361, -14.312, -14.641, -14.774, -15.159, -16.004, -22.153]); E3 = 1.6
T = BJD - 2457000.0      # BTJD, as the eclipse times
def v12(T, P2, tp, A, e, w):
    h = 0.01
    z = lambda t: ltte(np.atleast_1d(t), P2, tp, A, e, w) / 1440 * C_AU_DAY     # AU, + = farther away
    return (z(T + h) - z(T - h)) / (2 * h) * AU_DAY_KMS                             # km/s, + = moving away
def fit_k(v):
    X = np.column_stack([np.ones_like(v), -v]); (g, k), *_ = np.linalg.lstsq(X / E3, V3 / E3, rcond=None)
    chi = float(np.sum(((V3 - X @ [g, k]) / E3) ** 2)); cov = np.linalg.inv(X.T @ X / E3 ** 2)
    return float(g), float(k), float(np.sqrt(cov[1, 1])), chi
args = (F['P2'], F['tp'], F['A_min'], F['e'], F['w'])
v = v12(T, *args); g, k, ke, chi = fit_k(v)
chi_const = float(np.sum(((V3 - np.average(V3, weights=np.full(7, 1 / E3 ** 2))) / E3) ** 2))
rng = np.random.default_rng(7); ks = []
for _ in range(400):
    P = rng.normal(F['P2'], F['P2_err']); A = abs(rng.normal(F['A_min'], F['A_err'])); e = float(np.clip(rng.normal(F['e'], F['e_err']), 0, 0.95))
    ks.append(fit_k(v12(T, P, F['tp'], A, e, F['w']))[1:4:2])
ks = np.array(ks)
m12 = F['m12']
out = dict(source='Irwin et al. 2018, AJ 156, 140, table 3 (v3) and section 5.3 (errors ~1.6 km/s)', n=7,
           orbit=dict(P2=F['P2'], e=F['e'], A_min=F['A_min']), gamma_kms=g, k=k, k_err=ke, chi2=chi, dof=5,
           chi2_constant_speed=chi_const, dof_constant=6, m12=m12, m3_from_k=m12 / k if k > 0 else None,
           m3_from_k_range=[m12 / (k + 2 * ke), m12 / (k - 2 * ke)] if k - 2 * ke > 0 else None,
           k_resampled_16_50_84=np.percentile(ks[:, 0], [16, 50, 84]).tolist(), frac_resampled_k_positive=float(np.mean(ks[:, 0] > 0)),
           v12_pred_kms=v.tolist(), v3_obs=V3.tolist(), v3_model=(g - k * v).tolist(), bjd=BJD.tolist())
print(json.dumps({a: b for a, b in out.items() if a not in ('v12_pred_kms', 'bjd')}, indent=1))
json.dump(out, open(f'{HERE}/data/rv_check.json', 'w'), indent=1)
