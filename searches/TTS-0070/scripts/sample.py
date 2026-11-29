"""The sample: every TIC star within 20 pc (TIC 'd' column), minus catalogue duplicates/splits/artifacts, minus
entries fainter than T mag 16 (2,730 of them at T 17-21: almost all spurious Gaia parallaxes of faint sources, and too
faint for TESS anyway), minus Alpha Centauri A/B (TIC 399646462, 471011145, 471011144). Sorted by distance.
   python3 sample.py  -> tic_20pc_raw.csv, sample.csv"""
import pandas as pd
from astroquery.mast import Catalogs
cols = ['ID', 'Tmag', 'Teff', 'rad', 'mass', 'logg', 'd', 'lumclass', 'contratio', 'disposition', 'GAIA', 'ra', 'dec', 'plx', 'objType', 'Vmag', 'typeSrc']
r = Catalogs.query_criteria(catalog='Tic', d=[0, 20.0]).to_pandas()
r[[c for c in cols if c in r.columns]].to_csv('tic_20pc_raw.csv', index=False)
r = r[r.disposition.isna() & (r.Tmag <= 16)]
r = r[~r.ID.astype(int).isin([399646462, 471011145, 471011144])].sort_values('d')
r[[c for c in cols if c in r.columns]].rename(columns={'ID': 'tic'}).to_csv('sample.csv', index=False)
print(len(r))
