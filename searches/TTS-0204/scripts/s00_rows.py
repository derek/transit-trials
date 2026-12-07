"""Rebuild the clean unlisted Gaia transit list (ops/astrobot/dr4_scout/README.md filter, incl. duration 0.3-1.3),
sorted by G; check rows 79-94 reproduce TTS-0203; write rows 95-110 and the shortlist minus stars already searched."""
import pandas as pd, glob, sys
d = pd.read_csv('ops/astrobot/dr4_scout/gaia_troi_not_on_nasa_toi_lists.csv')
c = d[(d.gaia_review.fillna('') != 'REJECTED') & (~d.eb.astype(bool)) & (d.num_in_transit >= 10) & (d.ruwe < 1.4)
      & d.duration_vs_sun_density_expected.between(0.3, 1.3)].sort_values('phot_g_mean_mag', kind='stable').reset_index(drop=True)
print('clean rows', len(c))
old = pd.read_csv('searches/TTS-0203/data/rows79_94.csv')
assert list(c.iloc[78:94].gaia_candidate_id) == list(old.gaia_candidate_id), 'rows 79-94 do not reproduce'
print('rows 79-94 reproduce TTS-0203')
r = c.iloc[94:110]; r.to_csv("searches/TTS-0204/data/rows95_110.csv", index=False)
seen = set()
for f in glob.glob('searches/*/data/*.csv') + glob.glob('searches/*/data/*.csv.gz'):
    if 'TTS-0204' in f: continue
    try: t = pd.read_csv(f, usecols=lambda x: x in ('source_id', 'gaia_candidate_id'))
    except Exception: continue
    for col in ('source_id', 'gaia_candidate_id'):
        if col in t: seen |= set(t[col].astype(str))
keep = r[~(r.source_id.astype(str).isin(seen) | r.gaia_candidate_id.isin(seen))]
print('already searched:', sorted(set(r.gaia_candidate_id) - set(keep.gaia_candidate_id)))
keep.to_csv('searches/TTS-0204/data/shortlist.csv', index=False)
print(keep[['gaia_candidate_id', 'phot_g_mean_mag', 'transit_period', 'num_in_transit']].to_string())
