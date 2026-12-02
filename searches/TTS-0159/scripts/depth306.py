"""Gaia B10: per-snapshot drops of TIC 306247349 at the TESS ephemeris, in G, BP and RP.
Usage: python3 depth306.py EPOCH_CSV OUT_CSV"""
import sys, numpy as np, pandas as pd
E = pd.read_csv(sys.argv[1]); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)].copy()
E['btjd'] = E.g_obs_time + 2455197.5 - 18.6/86400 - 2457000
P = 2*0.1430839; T0 = 2307.37309
E['phase'] = ((E.btjd - T0)/P + 0.5) % 1 - 0.5
E['min_from_primary'] = E.phase*P*1440
E['min_from_secondary'] = (((E.btjd - T0)/P) % 1 - 0.5)*P*1440
win = 8.0   # minutes: inside the ~12-15 min eclipses (TESS box 12 min)
E['where'] = np.where(np.abs(E.min_from_primary) < win, 'primary',
             np.where(np.abs(E.min_from_secondary) < win, 'secondary', 'outside'))
for b in ['g', 'bp', 'rp']:
    out = E[E['where'] == 'outside'][f'{b}_flux']
    med = np.nanmedian(out); E[f'{b}_drop_pct'] = (1 - E[f'{b}_flux']/med)*100
    print(b, 'outside median', med, 'robust scatter %', 1.4826*np.nanmedian(np.abs(out/med-1))*100)
cols = ['btjd', 'phase', 'min_from_primary', 'min_from_secondary', 'where', 'g_drop_pct', 'bp_drop_pct', 'rp_drop_pct', 'g_flux_over_error']
E[cols].to_csv(sys.argv[2], index=False)
print(E[E['where'] != 'outside'][cols].to_string())
print(E.sort_values('g_drop_pct', ascending=False)[cols].head(8).to_string())
print('counts', E['where'].value_counts().to_dict())
