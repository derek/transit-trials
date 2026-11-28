"""Pick TESS planets/TOIs whose individual transits are strong enough to time.
Cuts (cheap, from the ExoFOP TOI table only):
  not FP/FA (TESS or TFOPWG); P > 0.5 d; >= 6 sectors spanning >= 20 sectors;
  >= 10 expected transits; expected single-transit SNR = SNR/sqrt(Ntr) > 8.
Writes data/targets.csv (planets to time) and data/all_tois_on_targets.csv (every TOI
on those stars, used to mask other planets' transits)."""
import sys, numpy as np, pandas as pd, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
OUT = '/mnt/project-files/discovery-tess-planets/ttv/data/'
t = lc.toi_table(); fetched = t.attrs.get('fetched_utc')
allt = t.copy()
t = t[~t['TFOPWG Disposition'].isin(['FP', 'FA']) & ~t['TESS Disposition'].isin(['FP', 'FA'])].copy()
def secs(s): return [int(x) for x in str(s).split(',') if x.strip().isdigit()]
t['nsec'] = t['Sectors'].apply(lambda s: len(secs(s)))
t['span_sec'] = t['Sectors'].apply(lambda s: (max(secs(s)) - min(secs(s))) if secs(s) else 0)
P = t['Period (days)']
t['ntr_exp'] = t.nsec * 25 / P
t['snr1_exp'] = t['Planet SNR'] / np.sqrt(t.ntr_exp.clip(lower=1))
sel = t[(P > 0.5) & (t.nsec >= 6) & (t.span_sec >= 20) & (t.ntr_exp >= 10) & (t.snr1_exp > 8)
        & t['Epoch (BJD)'].notna() & t['Duration (hours)'].notna()].copy()
cols = ['TIC ID', 'TOI', 'TFOPWG Disposition', 'Planet Name', 'Period (days)', 'Period (days) err',
        'Epoch (BJD)', 'Duration (hours)', 'Depth (ppm)', 'Planet SNR', 'TESS Mag', 'Stellar Eff Temp (K)',
        'Stellar Radius (R_Sun)', 'nsec', 'span_sec', 'ntr_exp', 'snr1_exp']
sel[cols].sort_values('TOI').to_csv(OUT + 'targets.csv', index=False)
star = set(sel['TIC ID'])
allt[allt['TIC ID'].isin(star)][['TIC ID', 'TOI', 'TFOPWG Disposition', 'TESS Disposition', 'Period (days)',
      'Epoch (BJD)', 'Duration (hours)', 'Depth (ppm)']].to_csv(OUT + 'all_tois_on_targets.csv', index=False)
json.dump({'toi_fetched_utc': fetched, 'n_planets': len(sel), 'n_stars': len(star)}, open(OUT + 'targets_meta.json', 'w'), indent=1)
print(len(sel), len(star), fetched)
print(sel['TFOPWG Disposition'].value_counts())
