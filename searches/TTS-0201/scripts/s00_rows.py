"""Rebuild the clean unlisted Gaia transit list (ops/astrobot/dr4_scout/README.md filter, incl. duration 0.3-1.3),
sorted by G; check rows 47-62 reproduce TTS-0200; write rows 63-78 and the shortlist minus stars already searched."""
import pandas as pd, glob, sys
d = pd.read_csv('ops/astrobot/dr4_scout/gaia_troi_not_on_nasa_toi_lists.csv')
c = d[(d.gaia_review.fillna('') != 'REJECTED') & (~d.eb.astype(bool)) & (d.num_in_transit >= 10) & (d.ruwe < 1.4)
      & d.duration_vs_sun_density_expected.between(0.3, 1.3)].sort_values('phot_g_mean_mag', kind='stable').reset_index(drop=True)
print('clean rows', len(c))
old = pd.read_csv('searches/TTS-0200/data/rows47_62.csv')
assert list(c.iloc[46:62].gaia_candidate_id) == list(old.gaia_candidate_id), 'rows 47-62 do not reproduce'
print('rows 47-62 reproduce TTS-0200')
r = c.iloc[62:78]; r.to_csv('searches/TTS-0201/data/rows63_78.csv', index=False)
seen = set()
for f in glob.glob('searches/*/data/*.csv') + glob.glob('searches/*/data/*.csv.gz'):
    if 'TTS-0201' in f: continue
    try: t = pd.read_csv(f, usecols=lambda x: x in ('source_id', 'gaia_candidate_id'))
    except Exception: continue
    for col in ('source_id', 'gaia_candidate_id'):
        if col in t: seen |= set(t[col].astype(str))
keep = r[~(r.source_id.astype(str).isin(seen) | r.gaia_candidate_id.isin(seen))]
print('already searched:', sorted(set(r.gaia_candidate_id) - set(keep.gaia_candidate_id)))
keep.to_csv('searches/TTS-0201/data/shortlist.csv', index=False)
print(keep[['gaia_candidate_id', 'phot_g_mean_mag', 'transit_period', 'num_in_transit']].to_string())
