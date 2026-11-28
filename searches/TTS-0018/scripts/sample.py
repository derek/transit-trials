"""M dwarfs within 10 deg of the north ecliptic pole (RA 270, Dec +66.56), Tmag < 13, from the TIC."""
import pandas as pd
from astroquery.mast import Catalogs
r=Catalogs.query_criteria(catalog='Tic',coordinates='270.0 66.5607',radius=10,
   Teff=[2600,3900],Tmag=[0,13],objType='STAR').to_pandas()
cols=['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx']
r=r[cols]; r=r[r.lumclass=='DWARF']; r=r[(r.rad<0.7)]
r.to_csv('tic_raw.csv',index=False); print(len(r)); print(r.describe().T[['min','max']])
