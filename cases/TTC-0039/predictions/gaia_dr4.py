"""What Gaia DR4 should show for TOI-173.01 (TIC 270341214) if the dip is a planet on this star.

Inputs (quoted in the output): Gaia DR3 row (cases/TTC-0039/data/gaia_dr3_row.json, lc.gaia_for_tic), the DIPLO
fit period and the undetrended per-dip depths (data/deep_spoc.json, data/per_dip.json), and the star mass range
1.13-1.41 solar masses (EXOFASTv2 fits on ExoFOP 1.13-1.20; TIC 8.2 and our measurement 1.41). Writes gaia_dr4.json.

    python3 cases/TTC-0039/predictions/gaia_dr4.py
"""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
g = json.load(open(os.path.join(D, 'gaia_dr3_row.json')))
fit = json.load(open(os.path.join(D, 'deep_spoc.json')))['details']['fit']
dips = [d for d in json.load(open(os.path.join(D, 'per_dip.json')))['dips'] if d.get('depth_ppm') and not d.get('partial')]
P = fit['P']; MJ = 1 / 1047.6
plx = g['parallax']


def a_au(P_d, Mtot):
    return ((P_d / 365.25) ** 2 * Mtot) ** (1 / 3)


def K_kms(P_d, M1, m2):          # edge-on (it transits), circular
    return 29.78 * m2 / (M1 + m2) ** (2 / 3) / (P_d / 365.25) ** (1 / 3)


def wobble_uas(P_d, M1, m2):
    return 1e3 * a_au(P_d, M1 + m2) * m2 / (M1 + m2) * plx


depths = np.array([d['depth_ppm'] for d in dips], float)
out = dict(case='TTC-0039', tic=270341214, gaia_dr3=str(g['source_id']), P_days=P, Mstar_range=[1.13, 1.41],
           plx_mas=plx, dist_pc=1000 / plx, G=g['phot_g_mean_mag'],
           dr3=dict(ruwe=g['ruwe'], ipd_frac_multi_peak=g['ipd_frac_multi_peak'], non_single_star=g['non_single_star'],
                    rv_nb_transits=g['rv_nb_transits'], rv_amplitude_robust_kms=g['rv_amplitude_robust'],
                    rv_chisq_pvalue=g['rv_chisq_pvalue'], radial_velocity=g['radial_velocity'],
                    radial_velocity_error=g['radial_velocity_error'], has_epoch_photometry=g['has_epoch_photometry']),
           undetrended_depth_ppm=dict(median=float(np.median(depths)), min=float(depths.min()), max=float(depths.max()),
                                      dips=len(depths), source='data/per_dip.json (whole dips only)'),
           inputs_source='data/gaia_dr3_row.json; data/deep_spoc.json (fit period); data/per_dip.json; star mass 1.13-1.41')
for M1 in (1.13, 1.41):
    out[f'M1_{M1}'] = dict(K_13MJ_kms=K_kms(P, M1, 13 * MJ), K_0p08_kms=K_kms(P, M1, 0.08),
                           wobble_13MJ_uas=wobble_uas(P, M1, 13 * MJ), wobble_0p08_uas=wobble_uas(P, M1, 0.08))
snap = g['phot_g_mean_flux_error'] / g['phot_g_mean_flux'] * math.sqrt(g['phot_g_n_obs']) / 3
out['snapshot_noise_ppm'] = snap * 1e6
med = float(np.median(depths))
out['gaia_depth_range_ppm'] = [0.9 * depths.min(), 1.1 * depths.max()]
out['snr_one_snapshot'] = med / (snap * 1e6)
out['fraction_of_time_in_dip'] = fit['T14_h'] / 24 / P
out['expected_in_dip_snapshots_of_dr4'] = dict(
    note='DR4 covers about 66 months; DR3 had phot_g_n_obs CCD looks over 34 months (~9 per snapshot)',
    snapshots_dr4_est=g['phot_g_n_obs'] / 9 * 66 / 34,
    in_dip_est=g['phot_g_n_obs'] / 9 * 66 / 34 * fit['T14_h'] / 24 / P)
out['method'] = ('K edge-on circular; wobble = a*m2/(M1+m2)*parallax; snapshot noise = DR3 phot_g_mean_flux_error/flux*'
                 'sqrt(n_obs)/3 (about 9 CCD looks per snapshot); Gaia depth range = undetrended TESS per-dip range, widened '
                 '10% each way for the G-band vs TESS-band difference; expected in-dip snapshots = snapshots x time fraction in dip')
json.dump(out, open(os.path.join(HERE, 'gaia_dr4.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
