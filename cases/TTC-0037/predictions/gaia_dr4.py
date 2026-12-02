"""What Gaia DR4 should show for TOI-2670.01 (TIC 190721237) if the dip is a planet on the bright star.

Inputs (each quoted in the output): Gaia DR3 row (searches/TTS-0136/data/gaia_dr3_row.json, lc.gaia_for_tic),
the DIPLO fit (searches/TTS-0136/data/deep.json), the speckle companion (ExoFOP, searches/TTS-0136/data/
exofop_190721237.json) and the star mass. No mass is measured for this star (the TIC leaves it blank); we use
1.1-1.35 solar masses: 1.12 from the CHIRON spectrum's log g 4.2 with the TIC radius 1.39, and 1.35 from Howard
et al. 2022's table. Writes gaia_dr4.json next to this file.

    python3 cases/TTC-0037/predictions/gaia_dr4.py
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
g = json.load(open(os.path.join(ROOT, 'searches/TTS-0136/data/gaia_dr3_row.json')))
fit = json.load(open(os.path.join(ROOT, 'searches/TTS-0136/data/deep.json')))['details']['fit']
P = fit['P']; MJ = 1 / 1047.6


def a_au(P_d, Mtot):
    return ((P_d / 365.25) ** 2 * Mtot) ** (1 / 3)


def K_kms(P_d, M1, m2):          # edge-on (it transits), circular
    return 29.78 * m2 / (M1 + m2) ** (2 / 3) / (P_d / 365.25) ** (1 / 3)


def wobble_uas(P_d, M1, m2, plx):
    return 1e3 * a_au(P_d, M1 + m2) * m2 / (M1 + m2) * plx


plx = g['parallax']
out = dict(case='TTC-0037', tic=190721237, gaia_dr3=str(g['source_id']), P_days=P, Mstar_range=[1.1, 1.35],
           plx_mas=plx, dist_pc=1000 / plx, G=g['phot_g_mean_mag'],
           dr3=dict(ruwe=g['ruwe'], ipd_frac_multi_peak=g['ipd_frac_multi_peak'], non_single_star=g['non_single_star'],
                    astrometric_excess_noise_mas=g['astrometric_excess_noise'], rv_nb_transits=g['rv_nb_transits'],
                    rv_amplitude_robust_kms=g['rv_amplitude_robust'], rv_chisq_pvalue=g['rv_chisq_pvalue'],
                    rv_renormalised_gof=g['rv_renormalised_gof'], radial_velocity=g['radial_velocity'],
                    radial_velocity_error=g['radial_velocity_error'], has_epoch_photometry=g['has_epoch_photometry']),
           inputs_source='searches/TTS-0136/data/gaia_dr3_row.json; searches/TTS-0136/data/deep.json (fit); star mass 1.1-1.35 (see docstring)')
for M1 in (1.1, 1.35):
    out[f'M1_{M1}'] = dict(K_13MJ_kms=K_kms(P, M1, 13 * MJ), K_0p08_kms=K_kms(P, M1, 0.08),
                           wobble_13MJ_uas=wobble_uas(P, M1, 13 * MJ, plx), wobble_0p08_uas=wobble_uas(P, M1, 0.08, plx))
# the speckle companion: 0.19" at 1.2-1.4 mag fainter (ExoFOP; Gemini/Zorro 2024-2026, SOAR 2021)
sep = 0.19; out['companion'] = dict(sep_arcsec=sep, dmag=[1.18, 1.39], projected_au=sep * 1000 / plx,
                                    period_yr_if_circular_face_on=math.sqrt((sep * 1000 / plx) ** 3 / 2.1),
                                    note='projected separation; total mass about 2.1 solar masses assumed; the true orbit is at least this long')
snap = g['phot_g_mean_flux_error'] / g['phot_g_mean_flux'] * math.sqrt(g['phot_g_n_obs']) / 3
out['snapshot_noise_ppm'] = snap * 1e6
out['depth_ppm'] = fit['k'] ** 2 * 1e6
out['method'] = ('K edge-on circular; wobble = a*m2/(M1+m2)*parallax; snapshot noise = DR3 phot_g_mean_flux_error/flux*'
                 'sqrt(n_obs)/3 (inflated by the unresolved companion); companion period = sqrt(a^3/Mtot) at the projected separation')
json.dump(out, open(os.path.join(HERE, 'gaia_dr4.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
