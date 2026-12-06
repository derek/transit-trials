# W6 control sample via DR4 bulk files (TAP down 3 Dec). Same cuts as frozen cmd_control_ids: no fM<0.02 orbit,
# RUWE < 1.4, parallax > 5 mas, G within the survivors' 5-95% range; 100 stars, seed 20261202.
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/dayone'); import bulk_dr4 as B
rng = np.random.default_rng(20261202)
tiers = pd.read_csv('wob_out/tiers_all.csv', usecols=['source_id', 'tier', 'G'])
g = tiers[~tiers.tier.isin(['Ruled out', 'Outside this search'])].G.dropna(); lo, hi = np.percentile(g, 5), np.percentile(g, 95)
d = B.DIRS['all_source_astrometry']; reg = B.files_by_region(d)
files = sorted(f for v in reg.values() for f in v); pick = rng.choice(len(files), 40, replace=False)
rows = []
for i in pick:
    path, size = files[i]; pf = B.pfile(path, size); gidx = int(rng.integers(pf.metadata.num_row_groups))
    t = pf.read_row_group(gidx, columns=['source_id', 'ruwe', 'parallax', 'in_gaia_source']).to_pandas()
    rows.append(t[(t.ruwe < 1.4) & (t.parallax > 5) & (t.in_gaia_source == True)]); print('file', i, len(t), len(rows[-1]), flush=True)
pool = pd.concat(rows)
orb = set(pd.read_csv('nss/orbits_light.csv', usecols=['source_id']).source_id)
pool = pool[~pool.source_id.isin(orb)].sort_values('source_id').sample(n=2000, random_state=20261202)   # like TAP TOP 2000
ph = B.answer('SELECT source_id, phot_g_mean_mag FROM gaiadr4.all_source_photometry WHERE source_id IN (' + ','.join(map(str, pool.source_id)) + ')')
pool = pool.merge(ph, on='source_id'); pool = pool[(pool.phot_g_mean_mag >= lo) & (pool.phot_g_mean_mag <= hi)].sort_values('source_id')
print('pool before G', len(pool), flush=True); print(f'G {lo:.1f}-{hi:.1f}; pool {len(pool)}')
pool.sample(n=min(100, len(pool)), random_state=20261202).to_csv('wob_out/control_ids.csv', index=False)
