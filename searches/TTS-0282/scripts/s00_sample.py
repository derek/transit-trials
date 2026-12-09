"""Draw a random sample of TIC dwarfs (Tmag 10-12.5) from one sky box; keep those with <2 TESS-SPOC sectors later."""
import sys, numpy as np, pandas as pd
from astroquery.mast import Catalogs
rng = np.random.default_rng(282)
out = []
for ra0 in rng.uniform(0, 340, 8):
    dec0 = rng.uniform(-60, 60)
    t = Catalogs.query_criteria(catalog='Tic', ra=[ra0, ra0+3], dec=[dec0, dec0+3], Tmag=[10, 12.5], objType='STAR',
                                 logg=[4.0, 5.0], Teff=[3800, 7000])
    d = t.to_pandas(); print(ra0, dec0, len(d), flush=True); out.append(d)
d = pd.concat(out)
d = d[['ID','ra','dec','Tmag','Teff','logg','rad']].rename(columns={'ID':'tic'}).sample(frac=1, random_state=282)
d.to_csv('data/pool.csv', index=False); print(len(d))
