"""Second-eclipse times used in the fit: per epoch the best pipeline (2-min, then 200-s TESS-SPOC, then QLP)
with SNR >= 7; 30-minute (2018-19) second eclipses are too weak (SNR < 7) and are left out."""
import os
import numpy as np, pandas as pd
W = os.environ.get('JIT_WORK', 'work') + '/out/'
a = pd.read_csv(W + 'eclipse_times_sec_all.csv'); a = a[a.snr >= 7]
a['r'] = a.src.map({'spoc2min': 0, 'tess-spoc': 1, 'qlp': 2})
rows = []
for k, g in a.groupby('k'):
    g = g.sort_values('r'); b = g.iloc[0].copy(); b['n_pipe'] = len(g)
    b['pipe_spread_min'] = g['T'].std() * 1440 if len(g) > 1 else np.nan
    b['eT_use'] = np.hypot(b.eT, g['T'].std() if len(g) > 1 else 0); rows.append(b)
d = pd.DataFrame(rows).drop(columns='r'); d.to_csv(W + 'fit_data_sec.csv', index=False)
print(len(d), d.src.value_counts().to_dict()); print(d[['k', 'src', 'T', 'oc_min', 'eT_min', 'snr', 'pipe_spread_min']].to_string())
