import pandas as pd
from astroquery.mast import Catalogs
r=Catalogs.query_criteria(catalog='Tic',coordinates='270.0 66.5607',radius=12,
   Teff=[4400,6000],Tmag=[0,11],logg=[4.1,5.0],objType='STAR').to_pandas()
cols=['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','Vmag','Kmag','rho','plx']
r=r[cols]; r=r[r.lumclass=='DWARF']; r=r[(r.rad<1.3)]
r.to_csv('tic_raw.csv',index=False); print(len(r)); print(r.describe().T[['min','max']])
