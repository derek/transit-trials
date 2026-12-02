"""Step 1: GJ 82 (TIC 445501347) in Gaia DR3 and DR4, and its similar-brightness neighbours' DR4 astrometry.
DR4 from the ESA bulk Parquet files by HTTP range reads (bulk_dr4.py, copied from discovery-gaia-dr4/dayone/);
DR3 from the bulk CSV GaiaSource_057431-057578.csv.gz (the file holding GJ 82; ESA TAP refused with 429 on 2 Dec).
Usage (from a work folder): python3 fetch.py <DR3 csv.gz path> <out dir>"""
import sys, json, os
import pandas as pd
import bulk_dr4 as b
dr3_csv, out = sys.argv[1], sys.argv[2]
DR3 = 505516521175942784
# 1. DR4 id via dr3_neighbourhood (GJ 82's id changed between releases)
nb = b.answer(f'SELECT * FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({DR3})')
nb.to_csv(f'{out}/gj82_dr3_neighbourhood.csv', index=False)
assert len(nb) == 1 and bool(nb.probable_match.iloc[0])
DR4 = int(nb.source_id.iloc[0])
# 2. every DR4 table that could hold a companion sign for it
tabs = {'GaiaSource': 'GaiaSource', 'AllSourceAstrometry': 'All-source/AllSourceAstrometry',
        'NssTwoBodyOrbit': 'Non-single_stars/NssTwoBodyOrbit', 'NssAccelerationAstro': 'Non-single_stars/NssAccelerationAstro',
        'NssMultipleOrbits': 'Non-single_stars/NssMultipleOrbits', 'NssNonLinearSpectro': 'Non-single_stars/NssNonLinearSpectro',
        'NssMultiplicity': 'Non-single_stars/NssMultiplicity', 'NssResolvedPair': 'Non-single_stars/NssResolvedPair',
        'NssVimFl': 'Non-single_stars/NssVimFl', 'NssMasses': 'Non-single_stars/NssMasses',
        'RvsTwoBodyOrbit': 'Spectroscopy/RvsTwoBodyOrbit', 'GaiaExoplanetCandidates': 'Performance_verification/GaiaExoplanetCandidates'}
rows = {}
for k, d in tabs.items():
    if k not in ('GaiaSource', 'AllSourceAstrometry'): b.SPARSE[d] = True
    r = b.read_ranges(d, [(DR4, DR4)], None)
    rows[k] = len(r)
    if len(r) and k in ('GaiaSource', 'AllSourceAstrometry'):
        r.T.to_csv(f'{out}/gj82_dr4_{k}.csv', header=['value'])
json.dump({'dr3_source_id': DR3, 'dr4_source_id': DR4, 'rows_per_table': rows}, open(f'{out}/gj82_dr4_tables.json', 'w'), indent=1)
# 3. DR3 rows of the whole bulk file; GJ 82's row and the comparison stars (same file, G within 1 mag, 5/6-parameter)
cols = ['source_id', 'ra', 'dec', 'phot_g_mean_mag', 'bp_rp', 'ruwe', 'parallax', 'astrometric_params_solved',
        'astrometric_excess_noise', 'astrometric_excess_noise_sig', 'astrometric_n_good_obs_al',
        'pmra', 'pmra_error', 'pmdec', 'pmdec_error', 'pmra_pmdec_corr', 'radial_velocity', 'non_single_star']
d3 = pd.read_csv(dr3_csv, comment='#', usecols=cols)
d3[d3.source_id == DR3].T.to_csv(f'{out}/gj82_dr3_gaia_source.csv', header=['value'])
g = float(d3.loc[d3.source_id == DR3, 'phot_g_mean_mag'].iloc[0])
s = d3[d3.phot_g_mean_mag.between(g - 1, g + 1) & (d3.astrometric_params_solved >= 31) & (d3.source_id != DR3)]
ids = [int(x) for x in s.source_id]
c4 = ['source_id', 'ruwe', 'astrometric_excess_noise', 'pmra', 'pmra_error', 'pmdec', 'pmdec_error', 'raw_g_mean_mag', 'astrometric_params']
d4 = b.read_ranges(b.DIRS['all_source_astrometry'], [(i, i) for i in ids], c4)
m = s.merge(d4, on='source_id', suffixes=('_3', '_4'))
# 4. control: which comparison stars DR4 gives a companion solution (orbit or acceleration)
nss = []
for k in ('nss_two_body_orbit', 'nss_acceleration_astro'):
    r = b.read_ranges(b.DIRS[k], [(i, i) for i in ids], ['source_id', 'solution_type'])
    r['table'] = k; nss.append(r)
pd.concat(nss).to_csv(f'{out}/comparison_dr4_companion_solutions.csv', index=False)
m.to_csv(f'{out}/comparison_stars.csv', index=False)
j = json.load(open(f'{out}/gj82_dr4_tables.json')); j['comparison_n_dr3'] = len(s); j['comparison_n_dr4_same_id'] = len(m)
json.dump(j, open(f'{out}/gj82_dr4_tables.json', 'w'), indent=1)
print(len(s), 'comparison stars in DR3,', len(m), 'found in DR4 under the same id')
