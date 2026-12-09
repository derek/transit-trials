"""Known answer: our finder on Gaia DR3 against the El-Badry 2021 key (see ../PLAN.md)."""
import sys, glob, json
import numpy as np, pandas as pd
sys.path.insert(0, '.')
import finder as F

stars = pd.concat([pd.read_csv(f) for f in sorted(glob.glob('/tmp/fp/dr3/[hg]*.csv'))], ignore_index=True)
stars = stars.drop_duplicates('source_id').reset_index(drop=True)
print('DR3 download rows', len(stars), flush=True)
stars.to_parquet('/tmp/fp/dr3/all_dr3.parquet')
d = F.prep(stars)
print('after star cuts', len(d), flush=True)
pairs = F.find_pairs(d)
pairs.to_parquet('/tmp/fp/dr3_pairs.parquet')
print('pairs', len(pairs), pairs.groupby('bin').size().to_dict(), flush=True)

e = pd.read_parquet('/tmp/fp/raw/eb.parquet')
K = F.K
e['v1'] = K * np.hypot(e.pmRA1, e.pmDE1) / e.Plx1
e['v2'] = K * np.hypot(e.pmRA2, e.pmDE2) / e.Plx2
e['dmu'] = np.hypot(e.pmRA1 - e.pmRA2, e.pmDE1 - e.pmDE2)
e['orb'] = 29.8 * np.sqrt(5 / e.sepAU) * e.Plx1 / K
key = e[(e.R <= 1) & (e.BinType == 'MSMS') & (e.theta * 3600 >= 3) & (1000 / e.Plx1 < 700) & (e.v1 > 85) & (e.v2 > 85)
        & (e.sepAU >= F.BINS[0]) & (e.sepAU <= F.BINS[-1]) & (e.dmu <= e.orb + 0.12)].copy()
# sigma_dmu <= 0.12 (the Ramirez & Buckley rule) needs Gaia errors: take them from the DR3 download (propagated error)
sd = stars.set_index('source_id')[['pmra_error', 'pmdec_error', 'pmra', 'pmdec']]
have = key.Source1.isin(sd.index) & key.Source2.isin(sd.index)
print('key before sigma rule', len(key), 'with errors available', int(have.sum()))
k = key[have]
a, b = sd.loc[k.Source1.values], sd.loc[k.Source2.values]
da, dd = a.pmra.values - b.pmra.values, a.pmdec.values - b.pmdec.values
sg = np.sqrt(da**2 * (a.pmra_error.values**2 + b.pmra_error.values**2) + dd**2 * (a.pmdec_error.values**2 + b.pmdec_error.values**2)) / np.maximum(np.hypot(da, dd), 1e-9)
sg_naive = np.sqrt(a.pmra_error.values**2 + b.pmra_error.values**2 + a.pmdec_error.values**2 + b.pmdec_error.values**2) / np.sqrt(2)
print('rows with sigma<=0.12: propagated', int((sg <= 0.12).sum()), ' naive', int((sg_naive <= 0.12).sum()), ' (Ramirez & Buckley: 9637)')
key = k[sg <= 0.12].copy()
print('key rows', len(key), flush=True)
fk = lambda a, b: tuple(sorted((int(a), int(b))))
found = set(fk(a, b) for a, b in zip(pairs.id1, pairs.id2))
key['hit'] = [fk(a, b) in found for a, b in zip(key.Source1, key.Source2)]
n, h = len(key), int(key.hit.sum())
from math import sqrt
z = 1.96; p = h / n
lo = (p + z*z/2/n - z*sqrt(p*(1-p)/n + z*z/4/n/n)) / (1 + z*z/n)
hi = (p + z*z/2/n + z*sqrt(p*(1-p)/n + z*z/4/n/n)) / (1 + z*z/n)
print('recall', h, n, round(p, 4), round(lo, 4), round(hi, 4))
# why misses
ids = set(d.source_id)
allids = set(stars.source_id)
miss = key[~key.hit]
r = {'both_in_prepped_list': int(np.sum([(a in ids) and (b in ids) for a, b in zip(miss.Source1, miss.Source2)])),
     'one_or_both_not_in_download': int(np.sum([not ((a in allids) and (b in allids)) for a, b in zip(miss.Source1, miss.Source2)])),
     'one_or_both_in_download_not_prepped': int(np.sum([((a in allids) and (b in allids)) and not ((a in ids) and (b in ids)) for a, b in zip(miss.Source1, miss.Source2)]))}
print(r)
key['bin'] = np.digitize(key.sepAU, F.BINS[1:-1])
print(key.groupby('bin').hit.agg(['sum', 'count']))
json.dump({'key': n, 'hit': h, 'recall': p, 'wilson': [lo, hi], 'miss_reasons': r, 'found_pairs': len(pairs),
           'by_bin_key': key.groupby('bin').hit.agg(['sum', 'count']).to_dict()}, open('../data_known_answer.json', 'w'), indent=1)
key[~key.hit].head(300).to_csv('../data_known_answer_misses_sample.csv', index=False)
