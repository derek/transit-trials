"""Headline numbers for the README, recomputed from the raw controls (run after s02_controls.py decoy/mc finish)."""
import json, numpy as np
from s01_fit import *
out = {}
R = grid(ni=141, nO=360); j = np.argmin(R[:, 3]); b = R[j]
vec, m3, a = cubic_coeffs(np.radians(b[0]), np.radians(b[1]), 1.9, P_D, E, W, TP, A_MIN*C_AU_MIN)
pred = b[2]*vec
out['fine_grid_best'] = dict(inc_deg=b[0], Omega_deg=b[1], k=b[2], chi2=b[3], m3_Msun=b[4], a_rel_AU=b[5], dof=1)
out['observed'] = dict(zip(('aE','aN','jE','jN'), Y.tolist())); out['sigma'] = SIG.tolist()
out['predicted_at_best'] = dict(zip(('aE','aN','jE','jN'), pred.tolist()))
out['pulls'] = ((Y - pred)/SIG).tolist()
# mirror solution (Omega + 180, -k) gives the same photocentre motion
mir = R[(np.abs(R[:, 1] - ((b[1]+180) % 360)) < 0.5) & (np.abs(R[:, 0]-b[0]) < 0.5)]
out['mirror_branch'] = dict(Omega_deg=float(mir[0, 1]), k=float(mir[0, 2]), chi2=float(mir[0, 3])) if len(mir) else None
M = 1.9 + b[4]; l3p = b[4]/M - b[2]; l3m = b[4]/M + b[2]
out['third_star_light_share'] = dict(k_positive_branch=l3p, k_negative_branch=l3m,
    ratio_to_pair_positive=l3p/(1-l3p), ratio_to_pair_negative=l3m/(1-l3m))
# amplitude of the photocentre acceleration vs the pull of the pair-third gravity
out['acc_total_mas_yr2'] = float(np.hypot(Y[0], Y[1])); out['acc_total_AU_yr2'] = float(np.hypot(Y[0], Y[1])/PLX)
# error propagation (timing P, A, e and pair mass)
mc = json.load(open('../data/mc.json')); c = np.array([r['chi2'] for r in mc]); k = np.array([abs(r['k']) for r in mc])
inc = np.array([r['inc'] for r in mc]); m3 = np.array([r['m3'] for r in mc]); m12 = np.array([r['m12'] for r in mc])
l3p = m3/(m12+m3) - k; l3m = m3/(m12+m3) + k
pc = lambda x: [float(v) for v in np.percentile(x, [5, 50, 95])]
out['mc'] = dict(n=len(mc), chi2=pc(c), abs_k=pc(k), inc_deg=pc(inc), m3_Msun=pc(m3), share_pos=pc(l3p), share_neg=pc(l3m),
                 ratio_pos=pc(l3p/(1-l3p)), ratio_neg=pc(l3m/(1-l3m)))
# decoys; compare with the same coarse grid used for them
Rc = grid(ni=24, nO=48); cc = Rc[:, 3].min(); out['coarse_grid_real_chi2'] = float(cc)
d = json.load(open('../data/decoy.json')); dc = np.array([r['chi2'] for r in d]); dk = np.array([abs(r['k']) for r in d])
n = len(d); thr = cc + 1e-9
ok = (dc <= thr); ok2 = ok & (dk <= 0.137)
from scipy.stats import beta
def wil(x, n, z=1.96):
    p = x/n; den = 1+z*z/n; c = (p+z*z/(2*n))/den; h = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return [float(c-h), float(c+h)]
out['decoys'] = dict(n=n, chi2_median=float(np.median(dc)), chi2_5_95=pc(dc)[::2], n_as_good=int(ok.sum()), frac_as_good=float(ok.mean()), wilson95=wil(int(ok.sum()), n),
                     n_as_good_and_k_in_range=int(ok2.sum()), frac2=float(ok2.mean()), wilson95_2=wil(int(ok2.sum()), n))
json.dump(out, open('../data/results.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
