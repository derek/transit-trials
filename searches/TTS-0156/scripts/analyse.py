"""Step 2: is GJ 82 unusual among similar stars in Gaia DR4? Writes ../data/numbers.json.
Two measures, each compared with the 1,000-odd stars of similar brightness in the same patch of sky:
 (a) DR4 RUWE (how badly a single-star motion fits; a wobble raises it);
 (b) change in proper motion from DR3 to DR4 (a slow orbit bends the path, so the two releases disagree).
For (b) the raw S/N assumes the published errors are right and the two frames agree; the comparison stars show
neither holds exactly, so we remove the median offset and rescale by the robust spread (MAD) of the stars.
Control: stars that DR4 itself gives a companion solution (orbit or acceleration) should stand out on (a) and (b)."""
import json
import numpy as np, pandas as pd
D = '../data/'
m = pd.read_csv(D + 'comparison_stars.csv')
g3 = pd.read_csv(D + 'gj82_dr3_gaia_source.csv', index_col=0)['value']
g4 = pd.read_csv(D + 'gj82_dr4_AllSourceAstrometry.csv', index_col=0)['value']
nss = pd.read_csv(D + 'comparison_dr4_companion_solutions.csv')
f = lambda s, k: float(s[k])

def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(k / n, 3), round(c - h, 3), round(c + h, 3)]

gj = dict(ruwe_3=f(g3, 'ruwe'), ruwe_4=f(g4, 'ruwe'), aen_3=f(g3, 'astrometric_excess_noise'), aen_4=f(g4, 'astrometric_excess_noise'),
          dra=f(g4, 'pmra') - f(g3, 'pmra'), dde=f(g4, 'pmdec') - f(g3, 'pmdec'),
          era=np.hypot(f(g3, 'pmra_error'), f(g4, 'pmra_error')), ede=np.hypot(f(g3, 'pmdec_error'), f(g4, 'pmdec_error')))
m['dra'] = m.pmra_4 - m.pmra_3; m['dde'] = m.pmdec_4 - m.pmdec_3
m['era'] = np.hypot(m.pmra_error_3, m.pmra_error_4); m['ede'] = np.hypot(m.pmdec_error_3, m.pmdec_error_4)
m['snr_raw'] = np.hypot(m.dra / m.era, m.dde / m.ede)
gj['snr_raw'] = float(np.hypot(gj['dra'] / gj['era'], gj['dde'] / gj['ede']))
off_ra, off_de = m.dra.median(), m.dde.median()
zra = (m.dra - off_ra) / m.era; zde = (m.dde - off_de) / m.ede
k_ra = 1.4826 * np.median(np.abs(zra - np.median(zra))); k_de = 1.4826 * np.median(np.abs(zde - np.median(zde)))
m['snr_cal'] = np.hypot(zra / k_ra, zde / k_de)
gj['snr_cal'] = float(np.hypot((gj['dra'] - off_ra) / gj['era'] / k_ra, (gj['dde'] - off_de) / gj['ede'] / k_de))
m['nss'] = m.source_id.isin(nss.source_id)
n = len(m)
def share(sub, col, v, below=True):
    k = int((sub[col] < v).sum()) if below else int((sub[col] >= v).sum()); return wilson(k, len(sub)) + [k, len(sub)]
red = m[m.bp_rp > 2]
out = {
  'gj82': {k: round(float(v), 4) for k, v in gj.items()},
  'comparison': {'n_dr3': json.load(open(D + 'gj82_dr4_tables.json'))['comparison_n_dr3'], 'n_matched': n, 'g_range': [round(f(g3, 'phot_g_mean_mag') - 1, 2), round(f(g3, 'phot_g_mean_mag') + 1, 2)],
                 'median_ruwe_3': round(float(m.ruwe_3.median()), 3), 'median_ruwe_4': round(float(m.ruwe_4.median()), 3),
                 'pm_offset_mas_yr': [round(float(off_ra), 4), round(float(off_de), 4)], 'error_scale': [round(float(k_ra), 2), round(float(k_de), 2)],
                 'median_snr_raw': round(float(m.snr_raw.median()), 2)},
  'share_lower_ruwe4_all': share(m, 'ruwe_4', gj['ruwe_4']),
  'share_lower_ruwe4_red': share(red, 'ruwe_4', gj['ruwe_4']),
  'share_lower_ruwe3_all': share(m, 'ruwe_3', gj['ruwe_3']),
  'share_lower_ruwe3_red': share(red, 'ruwe_3', gj['ruwe_3']),
  'share_pm_change_at_least_gj82': share(m, 'snr_cal', gj['snr_cal'], below=False),
  'control': {'n_with_dr4_companion_solution': int(m.nss.sum()),
              'median_ruwe4_pct_with': round(float(m.ruwe_4.rank(pct=True)[m.nss].median()), 3),
              'median_ruwe4_pct_without': round(float(m.ruwe_4.rank(pct=True)[~m.nss].median()), 3),
              'median_pmchange_pct_with': round(float(m.snr_cal.rank(pct=True)[m.nss].median()), 3),
              'median_pmchange_pct_without': round(float(m.snr_cal.rank(pct=True)[~m.nss].median()), 3),
              'top10pct_either_with': wilson(int(((m.ruwe_4.rank(pct=True) > 0.9) | (m.snr_cal.rank(pct=True) > 0.9))[m.nss].sum()), int(m.nss.sum())),
              'top10pct_either_without': wilson(int(((m.ruwe_4.rank(pct=True) > 0.9) | (m.snr_cal.rank(pct=True) > 0.9))[~m.nss].sum()), int((~m.nss).sum())),
              'gj82_top10pct_either': bool(share(m, 'ruwe_4', gj['ruwe_4'])[0] > 0.9 or share(m, 'snr_cal', gj['snr_cal'], below=False)[0] < 0.1)},
}
# rough wobble size of a Jupiter-mass planet (estimate only, not a measured limit): a_star = a * Mp/M*, in mas at the star's distance
plx = f(g4, 'parallax'); mstar = 0.383  # Destriez et al. 2026 table, M = 0.383 Msun
out['estimate_jupiter_wobble_mas'] = {f'{a} au (P {np.sqrt(a**3/mstar):.1f} yr)': round(a * 9.546e-4 / mstar * plx, 3) for a in (0.5, 1, 2, 3, 5)}
json.dump(out, open(D + 'numbers.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
