"""Extra numbers for the README (not part of the written rule): (a) how many Gaia epochs sit within 1x, 1.5x, 2x Gaia's duration
of Gaia's own ephemeris (num_in_transit says 12; s03 found 4 within half a duration); (b) the drop in Gaia's blue (BP) and red (RP)
bands at the three epochs TESS puts in the flat bottom, against each band's own median and scatter."""
import json, numpy as np, pandas as pd, pyarrow.parquet as pq
R = pq.read_table('data/gaia_dr4_epoch_photometry_2931066178799941888.parquet').to_pandas()
G = pd.read_csv('data/gaia_vari_planetary_transit.csv').iloc[0]; T = json.load(open('data/tess_ephemeris.json'))
P, D, t0 = G.transit_period, G.transit_duration, G.transit_reference_time
ph = ((R.g_obs_time - t0)/P + 0.5) % 1 - 0.5
out = {f'within_{m}x_duration': int((np.abs(ph*P) <= m*D/2).sum()) for m in (1, 2, 3, 4)}
bt = R.g_obs_time + 2455197.5 - 2457000; n = np.round((bt - T['T0_btjd'])/T['P']); dt = (bt - T['T0_btjd'] - n*T['P'])
bottom = np.abs(dt) <= T['T14_d']/2 - T['T12_d']
for band in ('g', 'bp', 'rp'):
    f = R[f'{band}_flux'].values; ok = np.isfinite(f) & (f > 0); med = np.median(f[ok & ~bottom])
    d = (1 - f/med)*1e3; sc = 1.4826*np.median(np.abs(d[ok & ~bottom] - np.median(d[ok & ~bottom])))
    sel = ok & bottom
    out[band] = dict(n_bottom=int(sel.sum()), drops_ppt=[round(float(x), 1) for x in d[sel]], mean_ppt=float(d[sel].mean()) if sel.any() else None,
                     scatter_ppt=float(sc), err_mean_ppt=float(sc/np.sqrt(max(sel.sum(), 1))))
json.dump(out, open('data/colour_and_count.json', 'w'), indent=1); print(json.dumps(out, indent=1))
