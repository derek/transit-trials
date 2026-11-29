"""TTS-0076 sample: bright subgiants (TIC logg 3.5-4.1, radius 1.6-3.5 Rsun, Teff 5000-6800 K, Tmag < 10)
within 12 deg of the south ecliptic pole (TESS continuous-viewing zone: many sectors, long baselines)."""
import pandas as pd
from astroquery.mast import Catalogs
r=Catalogs.query_criteria(catalog='Tic',coordinates='90.0 -66.5607',radius=12,
   Teff=[5000,6800],Tmag=[0,10],logg=[3.5,4.1],objType='STAR').to_pandas()
cols=['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx']
r=r[cols]; r=r[(r.rad>=1.6)&(r.rad<=3.5)]
r.to_csv('tic_raw.csv',index=False); print(len(r)); print(r.describe().T[['min','50%','max']])
