"""Cases TTC-0035..0041: why test N6 was not run (information only). Expected number of snapshots inside a dip
= snapshots x dip length / period (an upper bound: the 'surely inside' rule keeps fewer). Depths and lengths are the
case pages' own numbers (case.yaml facts). Usage: python3 not_run.py EPOCH_DIR OUT_JSON"""
import sys, json, numpy as np, pandas as pd
ed, outp = sys.argv[1:3]
C = {  # case: (P days, dip length h or None, depth fraction, source)
 'TTC-0036': (13.5627, 8.7, 0.0139, 'case.yaml facts: Period / Dip depth / Dip length'),
 'TTC-0037': (12.92671, 3.5, 0.0037, 'case.yaml facts'),
 'TTC-0038': (0.82959, None, 0.0002, 'case.yaml facts (dip length not used)'),
 'TTC-0039': (29.75378, 8.0, 0.0056, 'case.yaml facts'),
 'TTC-0040': (29.8719, None, 0.0007, 'case.yaml facts (dip length not used)'),
 'TTC-0041': (19.47231, 7.3, 0.0044, 'case.yaml facts'),
 'TTC-0035': (None, None, None, 'Quartet: two eclipsing pairs (13.62 d and 10.39 d) of a four-star system; not attempted'),
}
out = {}
for c, (P, L, dep, src) in C.items():
    D = pd.read_csv(f'{ed}/ep_{c}.csv.gz'); D = D[np.isfinite(D.g_flux) & (D.g_flux > 0)]
    f = D.g_flux.values; med = np.median(f); sc = 1.4826 * np.median(np.abs(f - med)) / med
    r = dict(n_snapshots=int(len(D)), scatter_frac=float(sc), source=src)
    if P and L:
        r['expected_in_dip_snapshots_upper_bound'] = float(len(D) * L / 24 / P)
        r['depth_over_one_snapshot_scatter'] = float(dep / sc)
    elif P:
        r['depth_over_one_snapshot_scatter'] = float(dep / sc)
    out[c] = r; print(c, r)
json.dump(out, open(outp, 'w'), indent=1)
