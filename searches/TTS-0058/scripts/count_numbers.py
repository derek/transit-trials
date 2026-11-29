"""Recompute every number quoted in README.md from the raw files in data/."""
import json, numpy as np, pandas as pd
out = {}
for n in ['ncvz', 'scvz']:
    d = pd.read_csv(f'data/tier1_{n}.csv.gz')
    t = json.load(open(f'data/tesscut_sectors_{n}.json'))
    ok = [r for r in t if r['sectors'] is not None]
    ns = np.array([len(r['sectors']) for r in ok])
    band = lambda lo, hi: [sum(lo <= s <= hi for s in r['sectors']) for r in ok]
    out[n] = dict(
        dwarfs=len(d), with_spoc_ffi_lc=int((d.n_spoc_ffi_sectors > 0).sum()),
        with_spoc_ffi_lc_by_G={f'{lo}-{lo+0.5}': int(((d.phot_g_mean_mag >= lo) & (d.phot_g_mean_mag < lo + 0.5) & (d.n_spoc_ffi_sectors > 0)).sum())
                               for lo in np.arange(13.5, 16.5, 0.5)},
        dwarfs_by_G={f'{lo}-{lo+0.5}': int(((d.phot_g_mean_mag >= lo) & (d.phot_g_mean_mag < lo + 0.5)).sum()) for lo in np.arange(13.5, 16.5, 0.5)},
        ruwe_over_1p4=int((d.ruwe > 1.4).sum()), dr3_non_single_star=int((d.non_single_star > 0).sum()),
        dr3_variable=int((d.phot_variable_flag == 'VARIABLE').sum()),
        tesscut_sample=len(t), tesscut_measured=len(ok), tesscut_sectors_median=float(np.median(ns)),
        tesscut_sectors_min=int(ns.min()), tesscut_sectors_max=int(ns.max()),
        tesscut_median_30min=float(np.median(band(1, 26))), tesscut_median_10min=float(np.median(band(27, 55))),
        tesscut_median_200s=float(np.median(band(56, 999))))
out['total_dwarfs'] = out['ncvz']['dwarfs'] + out['scvz']['dwarfs']
out['total_with_spoc_ffi_lc'] = out['ncvz']['with_spoc_ffi_lc'] + out['scvz']['with_spoc_ffi_lc']
json.dump(out, open('numbers.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
