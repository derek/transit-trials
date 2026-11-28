"""One eclipse time per epoch for the orbit fit: 2-min SPOC where present, else TESS-SPOC full-frame, else QLP.
Each time's error gets the pipeline-to-pipeline spread added in quadrature (when two or more pipelines timed it)."""
import os
import numpy as np, pandas as pd
W = os.environ.get('JIT_WORK', 'work') + '/out/'
a = pd.read_csv(W + 'eclipse_times_all.csv')
pref = {'spoc2min': 0, 'tess-spoc': 1, 'qlp': 2}
a['r'] = a.src.map(pref)
rows = []
for k, g in a.groupby('k'):
    g = g.sort_values('r'); best = g.iloc[0].copy()
    spread = g['T'].std() if len(g) > 1 else np.nan
    best['n_pipe'] = len(g); best['pipe_spread_min'] = spread * 1440 if len(g) > 1 else np.nan
    best['eT_fit'] = best['eT_min'] / 1440
    best['eT_use'] = np.hypot(best['eT'], spread if len(g) > 1 else 0)
    bs = g['b'].std() if len(g) > 1 else 0.01
    best['eb_use'] = np.hypot(0.01, bs if np.isfinite(bs) else 0)
    rows.append(best)
d = pd.DataFrame(rows).drop(columns='r').sort_values('k')
d.to_csv(W + 'fit_data.csv', index=False)
print(len(d), 'eclipses;', d.src.value_counts().to_dict())
print('median pipeline spread %.2f min, max %.2f' % (np.nanmedian(d.pipe_spread_min), np.nanmax(d.pipe_spread_min)))
print(d[['k', 'src', 'sec', 'T', 'oc_min', 'eT_min', 'pipe_spread_min', 'b']].to_string())
