"""What Gaia DR4 would need to show for TOI-4505.01 (TIC 150299840): the numbers behind the case's DR4 prediction.

Inputs: the deep tests' star (searches/TTS-0140/data/deep.json: our mass and radius), the fitted period, and Gaia DR3 for the star
(lccache.gaia_for_tic, which maps the TIC's DR2 id to DR3). Writes cases/TTC-0041/predictions/gaia_dr4.json.

- Speed swing K (edge-on, circular) that a companion of a given mass on the 19.47-day orbit would cause, for a
  13-Jupiter-mass object (the planet/brown-dwarf line), 0.08 solar masses (the smallest star) and 0.3.
- Gaia's speed precision for one visit, from DR3: radial_velocity_error * sqrt(2 N / pi) (Katz et al. 2023), and
  the swing DR4 could detect at 5 sigma with N_DR4 visits: K_5 = 5 sigma_1 / sqrt(N_DR4 / 2).
- The photocentre wobble on the sky for the same companions (a * m2 / (M1 + m2) * parallax, dark companion).
"""
import json, math, os, sys
import lccache as lc

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # searches/TTS-0140
CASE = os.path.join(here, '..', '..', 'cases', 'TTC-0041')
deep = json.load(open(os.path.join(here, 'data/deep.json')))
sm = deep['details']['star']
P = deep['details']['fit'].get('P') or 19.472189
M1 = float(sm['M'])
g = lc.gaia_for_tic(150299840)
MSUN_MJ = 1047.57


def K_kms(m2_msun):
    G = 6.674e-11; Ms = 1.989e30
    Ps = P * 86400
    return (2 * math.pi * G / Ps) ** (1 / 3) * m2_msun * Ms / ((M1 + m2_msun) * Ms) ** (2 / 3) / 1e3


def wobble_uas(m2_msun):
    a_au = ((M1 + m2_msun) * (P / 365.25) ** 2) ** (1 / 3)
    return a_au * m2_msun / (M1 + m2_msun) * float(g['parallax']) * 1e3


N3 = int(g['rv_nb_transits'])
sig1 = float(g['radial_velocity_error']) * math.sqrt(2 * N3 / math.pi)
N4 = round(N3 * 66 / 34)            # DR4 covers 66 months against DR3's 34
out = dict(
    case='TTC-0041', tic=150299840, gaia_dr3=str(g['source_id']), P_days=P, M1_msun=M1,
    inputs_source='searches/TTS-0140/data/deep.json (star mass), lccache.gaia_for_tic (Gaia DR3)',
    ruwe_dr3=float(g['ruwe']), non_single_star_dr3=int(g['non_single_star']), nss_solution_dr3='Acceleration9 (I/357/acc9, significance 20.8)',
    vbroad_kms=float(g['vbroad']), rv_nb_transits_dr3=N3, rv_error_dr3_kms=float(g['radial_velocity_error']),
    rv_amplitude_robust_dr3_kms=float(g['rv_amplitude_robust']), rv_chisq_pvalue_dr3=float(g['rv_chisq_pvalue']),
    rv_renormalised_gof_dr3=float(g['rv_renormalised_gof']), parallax_mas=float(g['parallax']),
    sigma_one_visit_kms=sig1, n_visits_dr4_expected=N4, K_detectable_5sigma_dr4_kms=5 * sig1 / math.sqrt(N4 / 2),
    K_13MJ_kms=K_kms(13 / MSUN_MJ), K_0p08_kms=K_kms(0.08), K_0p3_kms=K_kms(0.3),
    wobble_13MJ_uas=wobble_uas(13 / MSUN_MJ), wobble_0p08_uas=wobble_uas(0.08), wobble_0p3_uas=wobble_uas(0.3),
    method='K edge-on circular; sigma_one_visit = radial_velocity_error*sqrt(2N/pi); N_DR4 = N_DR3*66/34; '
           'K_5 = 5*sigma_one_visit/sqrt(N_DR4/2); wobble = a*m2/(M1+m2)*parallax (dark companion)')
# the smallest companion mass DR4 speeds could catch at 5 sigma on this orbit
lo, hi = 1e-4, 1.5
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if K_kms(mid) < out['K_detectable_5sigma_dr4_kms'] else (lo, mid)
out['min_mass_detectable_dr4_msun'] = hi
os.makedirs(os.path.join(CASE, 'predictions'), exist_ok=True)
json.dump(out, open(os.path.join(CASE, 'predictions/gaia_dr4.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
