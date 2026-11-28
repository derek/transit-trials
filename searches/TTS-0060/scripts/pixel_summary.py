"""Summarise the pixel test from pixel3.py output. The target is the nearest Gaia source to the
catalogue position (HD 160861's catalogue position is 1.3" from its Gaia DR3 position, so a fixed
1" match would miss it). A neighbour 'could cause the eclipse' if it is no fainter than
dmag_max + 0.5, where dmag_max = -2.5 log10(lost light / target light)."""
import json, numpy as np, pandas as pd, sys
D = sys.argv[1] if len(sys.argv) > 1 else 'data/pixel'
out = {}
for tic in (237290473, 255921197, 233193944):
    S = pd.read_csv(f'{D}/pixel_{tic}_sectors.csv'); H = pd.read_csv(f'{D}/pixel_{tic}_hypotheses.csv', dtype={'gaia': str})
    t = H.loc[H.sep.idxmin()]
    dep = float(np.median(S.depth_vs_target)); dmax = -2.5 * np.log10(min(dep, 1))
    others = H[H.sep > t.sep]
    able = others[others.dG <= dmax + 0.5]
    n = len(S); mra, mde = S.dra.mean(), S.dde.mean()
    err = np.hypot(S.dra.std(ddof=1), S.dde.std(ddof=1)) / np.sqrt(2 * n)
    out[tic] = dict(sectors=n, target_gaia=t.gaia, target_G=round(float(t.G), 2), target_sep_from_catalogue_arcsec=round(float(t.sep), 2),
                    best_fit_source_is_target=bool(H.sort_values('chi2').iloc[0].gaia == t.gaia),
                    mean_offset_arcsec=round(float(np.hypot(mra, mde)), 2), mean_offset_err_arcsec=round(float(err), 2),
                    sector_offsets_within_3arcsec=int((S.centroid_offset_arcsec < 3).sum()),
                    median_depth_vs_target=round(dep, 4), faintest_possible_source_dmag=round(dmax, 2),
                    n_neighbours_bright_enough=len(able), n_bright_enough_not_excluded=int((able.dchi2_vs_target < 25).sum()),
                    min_dchi2_bright_enough=round(float(able.dchi2_vs_target.min()), 0) if len(able) else None,
                    nearest_other_sep_arcsec=round(float(others.sep.min()), 1), nearest_other_dG=round(float(others.loc[others.sep.idxmin(), 'dG']), 2),
                    nearest_other_dchi2=round(float(others.loc[others.sep.idxmin(), 'dchi2_vs_target']), 0))
json.dump(out, open(f'{D}/pixel_summary.json', 'w'), indent=1); print(json.dumps(out, indent=1))
