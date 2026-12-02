"""Could a star orbiting TOI-173 every 29.75 days hide in Gaia DR3's speed summary?

Gaia DR3 measured this star's speed on 7 visits (rv_nb_transits) and reports their robust peak-to-peak spread
(rv_amplitude_robust) and the chance that a constant speed gives that much scatter (rv_chisq_pvalue). We draw 7
random visit times over Gaia DR3's 34 months, put a companion on the 29.75-day orbit (edge-on, because it
transits; circular, and also eccentricity 0.2 at random orientation), add Gaia's per-visit noise, and count how
often the spread comes out as small as Gaia's. Archival analysis; it assumes the dip is on this star.

    python scripts/gaia_rv_check.py data/gaia_dr3_row.json data/gaia_rv_check.json
"""
import json, sys
import numpy as np

g = json.load(open(sys.argv[1]))
P = 29.7537; N = int(g['rv_nb_transits']); amp_obs = float(g['rv_amplitude_robust'])
# per-visit noise: DR3 radial_velocity_error = sqrt(pi/2N * eps^2 + 0.11^2) for bright stars -> eps ~ error*sqrt(2N/pi)
sig = float(g['radial_velocity_error']) * np.sqrt(2 * N / np.pi)
MJ = 1 / 1047.6
rng = np.random.default_rng(20261202)


def K(M1, m2, e=0.0):
    return 29.78 * m2 / (M1 + m2) ** (2 / 3) / (P / 365.25) ** (1 / 3) / np.sqrt(1 - e * e)


def kepler_E(M, e):
    E = M.copy()
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def p_small(Kkms, e, n=20000):
    t = rng.uniform(0, 34 * 30.44, size=(n, N))
    ph = rng.uniform(0, 2 * np.pi, size=(n, 1)); w = rng.uniform(0, 2 * np.pi, size=(n, 1))
    M = 2 * np.pi * t / P + ph
    E = kepler_E(M, e); nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    v = Kkms * (np.cos(nu + w) + e * np.cos(w)) + rng.normal(0, sig, size=(n, N))
    return float(np.mean(v.max(1) - v.min(1) <= amp_obs))


out = dict(P_days=P, gaia_visits=N, gaia_rv_amplitude_robust_kms=amp_obs, gaia_rv_chisq_pvalue=g['rv_chisq_pvalue'],
           per_visit_noise_kms=round(sig, 3), star_mass_range=[1.13, 1.41], rows=[])
for M1 in (1.13, 1.41):
    for label, m2 in (('13 Jupiter masses', 13 * MJ), ('0.08 solar masses', 0.08), ('0.2 solar masses', 0.2)):
        for e in (0.0, 0.2):
            k = K(M1, m2, e)
            out['rows'].append(dict(M1=M1, companion=label, e=e, K_kms=round(float(k), 2),
                                    p_spread_as_small_as_gaia=p_small(k, e)))
out['method'] = __doc__.strip().splitlines()[2:7]
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for r in out['rows']: print(r)
print('noise', sig)
