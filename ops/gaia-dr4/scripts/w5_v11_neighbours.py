# W5 v1.1 neighbour answers (approved 3 Dec 2026 05:09Z): count only in_gaia_source = True neighbours. Run from the scratch dir holding wob_out/ and qcache_local/.
import sys, glob, pandas as pd, numpy as np
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/dayone'); import bulk_dr4 as B
nb = pd.read_csv('wob_out/neighbours_shortlist.csv'); short = set(nb.source_id)
side = pd.read_csv('wob_out/side.csv', usecols=['source_id', 'phot_g_mean_mag']).set_index('source_id').phot_g_mean_mag
rows, seen = [], {}
for f in glob.glob('qcache_local/*.csv'):
    try: c = pd.read_csv(f)
    except Exception: continue
    if 'phot_g_mean_mag' not in c: continue
    for s in [s for s in c.source_id if s in short]:
        g = side.get(s, np.nan); o = c[c.source_id != s]
        seen[s] = dict(g=g, n_nan=int(o.phot_g_mean_mag.isna().sum()))
        rows += [dict(star=s, nb=int(x), nbg=y) for x, y in zip(o.source_id, o.phot_g_mean_mag)
                 if not (y >= g + 4)]          # brighter than G+4, or G missing (both matter to the rule)
r = pd.DataFrame(rows); ids = sorted(set(r.nb)); out = []
for i in range(0, len(ids), 500):
    out.append(B.answer('SELECT source_id, in_gaia_source FROM gaiadr4.all_source_astrometry WHERE source_id IN (' + ','.join(map(str, ids[i:i+500])) + ')'))
a = pd.concat(out).rename(columns={'source_id': 'nb'}); r = r.merge(a, on='nb', how='left')
rc = r[r.in_gaia_source == True]
res = []
for s in short:
    if s not in seen or not np.isfinite(seen[s]['g']): res.append((s, None)); continue
    x = rc[rc.star == s]
    if (x.nbg < seen[s]['g'] + 4).any(): res.append((s, True))
    elif x.nbg.isna().any(): res.append((s, None))
    else: res.append((s, False))
o = pd.DataFrame(res, columns=['source_id', 'nb']); o.to_csv('wob_out/neighbours_shortlist_v11_DRAFT.csv', index=False)
print('DONE', o.nb.astype(str).value_counts().to_dict())
