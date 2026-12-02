"""Archival HARPS radial velocities of TOI-2670 (TYC 7150-787-1) against the transit period.

Data: HARPS-RVBank (Perdelwitz et al. 2024, A&A 683, A125; VizieR J/A+A/683/A125/table4), 8 spectra from
2021 (ESO programmes 105.20L0 and 108.22L8), column DRVmlc (nightly-zero-point-corrected relative RV).
Model: circular orbit at the transit period and time (from DIPLO), one offset per observing season
(the two seasons used different masks and a companion 0.19" away can add a slow drift), plus jitter.
Gives the star's wobble at the transit period, K, and the companion mass it implies.

    python harps_rv.py harps_rv.tsv ../diplo/results.json OUT.json
"""
import json, sys
import numpy as np
from scipy.optimize import least_squares

rows = [l.split('\t') for l in open(sys.argv[1]) if l[:1] not in '#-' and l.strip() and not l.startswith('_r') and not l.startswith('arcsec')]
hdr = [h.strip() for h in open(sys.argv[1]).read().split('\n') if h.startswith('_r')][0].split('\t')
ix = {h.strip(): i for i, h in enumerate(hdr)}
t = np.array([float(r[ix['BJD']]) for r in rows])
v = np.array([float(r[ix['DRVmlc']]) for r in rows])
e = np.array([float(r[ix['e_DRVmlc']]) for r in rows])
V = json.load(open(sys.argv[2]))['signals'][0]['vet']
P, t0 = V['P'], V['t0'] + 2457000.0
season = (t > 2459450).astype(int)
ph = 2 * np.pi * (t - t0) / P


def model(p):
    K, g0, g1 = p[:3]
    return -K * np.sin(ph) + np.where(season == 0, g0, g1)    # circular orbit: star's RV crosses zero going negative... at transit


def fit(jit):
    s = np.sqrt(e**2 + jit**2)
    r = least_squares(lambda p: (v - model(p)) / s, [10, 0, 0])
    J = r.jac; cov = np.linalg.inv(J.T @ J)
    return r.x, np.sqrt(np.diag(cov)), float(np.sum(r.fun**2))


# no-planet model: offsets only
def chi2_flat(jit):
    s = np.sqrt(e**2 + jit**2); c = 0
    for k in (0, 1):
        m = season == k; w = 1 / s[m]**2; mu = np.sum(w * v[m]) / np.sum(w); c += np.sum(((v[m] - mu) / s[m])**2)
    return float(c)


out = dict(source='VizieR J/A+A/683/A125/table4 (HARPS-RVBank, Perdelwitz et al. 2024), column DRVmlc', n=len(t),
           P=P, t0_bjd=t0, rv_ptp_ms=float(v.max() - v.min()), err_median_ms=float(np.median(e)), fits={})
for jit in (0.0, 10.0, 20.0):
    p, pe, c2 = fit(jit)
    out['fits'][f'jitter_{jit:g}'] = dict(K=float(p[0]), K_err=float(pe[0]), chi2=c2, chi2_no_orbit=chi2_flat(jit), dof=len(t) - 3)
# mass from K (circular, sin i = 1 since it transits): M2 = K (P/(2 pi G))^(1/3) M1^(2/3)
G = 6.674e-11; Ms = 1.989e30; Mj = 1.898e27
for M1 in (1.2, 1.35):
    K = abs(out['fits']['jitter_10']['K']); Ke = out['fits']['jitter_10']['K_err']
    f = (P * 86400 / (2 * np.pi * G))**(1 / 3) * (M1 * Ms)**(2 / 3) / Mj
    out[f'mass_MJ_M1_{M1}'] = dict(best=float(K * f), upper_3sigma=float((K + 3 * Ke) * f))
# a star (>= 0.08 Msun = 84 MJ) at this period would swing the target by:
M2 = 0.08 * Ms
out['K_for_0p08_Msun_ms'] = float((2 * np.pi * G / (P * 86400))**(1 / 3) * M2 / ((1.35 * Ms + M2)**(2 / 3)))
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print(json.dumps(out, indent=1))
