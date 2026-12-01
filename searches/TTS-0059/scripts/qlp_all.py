"""Full QLP coverage (1 Dec 2026): every QLP per-sector target list published at MAST (sectors 1-105 answered;
106-110 return 404, not yet published), filtered by qlptl.py to stars within 6.3 deg of the ecliptic poles. Adds
`qlp_sectors_all` / `n_qlp_all` to both tier-1 lists (stars with tic_v82 <= 0 get -1: no id, so not measurable)
and writes data/qlp_all_summary.json. The first pass's `qlp_sampled_sectors` columns are left as they were.
usage: qlp_all.py QLP_DIR   (run from searches/TTS-0059)"""
import sys, glob, json, numpy as np, pandas as pd
QD = sys.argv[1]
files = sorted(glob.glob(f'{QD}/s*.csv'))
secs = [int(f[-8:-4]) for f in files]
assert secs == list(range(1, len(secs) + 1)), 'missing QLP sectors: rerun qlptl.py'
q = pd.concat([pd.read_csv(f) for f in files])
out = {'qlp_sectors_published': [1, len(secs)]}
for patch in ['ncvz', 'scvz']:
    p = f'data/tier1_{patch}_tic_qlp.csv.gz'; d = pd.read_csv(p)
    qq = q[q.patch == patch]
    by = qq.groupby(qq.tic.astype(np.int64)).sector.apply(lambda s: sorted(set(s)))
    seen = sorted(set(qq.sector))
    lst = [by.get(t, []) if t > 0 else None for t in d.tic_v82.values]
    d['qlp_sectors_all'] = [';'.join(map(str, x)) if x is not None else '' for x in lst]
    d['n_qlp_all'] = [len(x) if x is not None else -1 for x in lst]
    d.to_csv(p, index=False)
    G = d.phot_g_mean_mag; m = d.n_qlp_all >= 0
    bands = {}
    for lo in np.arange(13.5, 16.5, 0.5):
        k = m & (G >= lo) & (G < lo + .5); n = d.n_qlp_all[k]
        bands[f'{lo}-{lo+0.5}'] = dict(stars=int(k.sum()), qlp_any=int((n > 0).sum()),
            median_sectors_if_any=float(np.median(n[n > 0])) if (n > 0).any() else 0.0)
    out[patch] = dict(stars=len(d), measured=int(m.sum()), sectors_seeing_patch=len(seen),
                      qlp_any=int((d.n_qlp_all > 0).sum()), by_G=bands)
json.dump(out, open('data/qlp_all_summary.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
