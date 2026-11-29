"""Sample: the 38 'dark partner' stars with dips deeper than 0.5% from TTS-0067 (data/deep_dips.csv),
joined to their Gaia DR3 orbit rows (TTS-0067 data/sample.csv). Writes data/sample.csv."""
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
d = pd.read_csv(os.path.join(ROOT, 'searches/TTS-0067/data/deep_dips.csv'))
s = pd.read_csv(os.path.join(ROOT, 'searches/TTS-0067/data/sample.csv'))
cols = ['tic', 'source_id', 'nss_solution_type', 'period', 'period_error', 'eccentricity', 'inc', 'parallax',
        'ra', 'dec', 'phot_g_mean_mag', 'bp_rp', 'ruwe', 'M1', 'M2dark', 'AMRF', 'nsec']
m = d[['tic', 'n', 'depth_max', 'ses_max']].merge(s[cols], on='tic', how='left')
assert len(m) == 38 and m.source_id.notna().all()
m.rename(columns={'period': 'gaia_P', 'period_error': 'gaia_P_err', 'depth_max': 'tts0067_depth_max',
                  'ses_max': 'tts0067_ses_max', 'n': 'tts0067_n'}).to_csv(os.path.join(HERE, '..', 'data/sample.csv'), index=False)
print(len(m))
