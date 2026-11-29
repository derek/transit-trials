"""The sample: A and F dwarfs (TIC Teff 6,500-10,000 K, logg >= 3.8) brighter than T mag 9, within 8 deg of the
north ecliptic pole (RA 270, Dec +66.56: the northern TESS continuous-viewing zone), not flagged as TIC duplicates.
   python3 sample.py -> sample.csv"""
import pandas as pd
from astroquery.mast import Catalogs
cols = ['ID', 'Tmag', 'Teff', 'rad', 'mass', 'logg', 'd', 'lumclass', 'contratio', 'disposition', 'GAIA', 'ra', 'dec', 'plx', 'Vmag', 'vsini']
r = Catalogs.query_criteria(coordinates='270 66.56', radius=8, catalog='Tic', Teff=[6500, 10000], Tmag=[-2, 9.0], objType='STAR').to_pandas()
r.to_csv('tic_raw.csv', index=False)
r = r[r.disposition.isna() & (r.logg >= 3.8)].sort_values('Tmag')
r[[c for c in cols if c in r.columns]].rename(columns={'ID': 'tic'}).to_csv('sample.csv', index=False)
print(len(r))
