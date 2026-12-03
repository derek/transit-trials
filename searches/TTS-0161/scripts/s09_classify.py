"""Plain class per sample star -> stars.csv."""
import json, pandas as pd, numpy as np
s = pd.read_csv('sample.csv'); M = pd.read_csv('matches.csv'); num = json.load(open('numbers.json'))
D = pd.read_csv('inject.csv'); C = pd.read_csv('catalogues.csv')
bad = {int(x[0]): x[1] for x in num['unmeasured_list']}
WAVE = {28123069: 'smooth brightness wave at the Gaia period (two humps per orbit, no dip); low points at Gaia\'s predicted line-up times within the ~0.17-orbit timing uncertainty',
        193712550: 'smooth wave at half the Gaia period, equally strong upside down (score 21.1 vs 21.5): not a dip',
        235679023: 'smooth wave at half the Gaia period, stronger upside down (score 65.3 vs 37.9): not a dip'}
rows = []
for r in s.itertuples():
    tic = None if pd.isna(r.tic) else int(r.tic)
    mr = M[(M.tic == tic) & ~M.invert] if tic else M.iloc[0:0]
    if tic is None: cls, why = 'unmeasured', 'no TIC star carries this Gaia id'
    elif tic in bad: cls, why = 'unmeasured', bad[tic]
    elif tic in WAVE: cls, why = 'wave, not a dip', WAVE[tic]
    elif len(mr): cls, why = 'known transiting companion recovered', f'{r.known_system}: dip at {mr.sort_values("sde").iloc[-1].P:.5f} d'
    elif isinstance(r.known_system, str): cls, why = 'known system, no dip', f'{r.known_system}: no dip at Gaia period'
    else: cls, why = 'no dip at Gaia period', ''
    rows.append(dict(gaia_id=r.gaia_candidate_id, source_id=r.source_id, tic=tic, known_system=r.known_system,
                     gaia_P=r.period, gaia_P_err=r.period_error, K_kms=r.semi_amplitude_primary, msini_MJ=round(r.msini_MJ, 1),
                     transit_prob=round(r.transit_prob, 3), Tmag=r.Tmag, cls=cls, why=why))
S = pd.DataFrame(rows); S.to_csv('stars.csv', index=False); print(S.cls.value_counts())
