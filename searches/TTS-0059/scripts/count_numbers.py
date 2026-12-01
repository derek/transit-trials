"""Recompute every number quoted in README.md from data/ (writes numbers.json)."""
import json, numpy as np, pandas as pd
out = {}
for n in ['ncvz', 'scvz']:
    d = pd.read_csv(f'data/tier1_{n}_tic_qlp.csv.gz'); G = d.phot_g_mean_mag
    m = d.tic_v82 >= -1
    band = lambda lo, hi: (G >= lo) & (G < hi)
    out[n] = dict(stars=len(d), tic_measured=int(m.sum()), tic_unmeasured=int((~m).sum()),
                  with_tic=int((d.tic_v82 > 0).sum()), no_tic_within_2as=int((d.tic_v82 == -1).sum()),
                  tic_ambiguous=int(d.tic_ambiguous.sum()),
                  tic_gaia_dr2_id_differs=int(((d.tic_v82 > 0) & ~d.tic_gaia_id_equal).sum()),
                  qlp_any_sampled={f'{lo}-{lo+0.5}': [int((m & band(lo, lo+.5) & (d.n_qlp_sampled > 0)).sum()), int((m & band(lo, lo+.5)).sum())]
                                   for lo in np.arange(13.5, 16.5, 0.5)},
                  qlp_any_total=int((d.n_qlp_sampled > 0).sum()))
s = json.load(open('data/match_summary.json'))
for n in s: out[n]['qlp_sampled_sectors'] = s[n]['qlp_sampled_sectors']; out[n]['qlp_per_sector'] = s[n]['qlp_per_sector']; out[n]['spoc_check'] = s[n]['spoc_check']
import os
if os.path.exists('data/match_rest_summary.json'): out['second_pass_2026_12_01'] = json.load(open('data/match_rest_summary.json'))
if os.path.exists('data/qlp_all_summary.json'): out['qlp_all_sectors_2026_12_01'] = json.load(open('data/qlp_all_summary.json'))
json.dump(out, open('numbers.json', 'w'), indent=1); print(json.dumps(out, indent=1))
