"""K and M dwarfs (TIC Teff 2600-5200 K, radius < 0.9 Rsun, DWARF) within 100 pc, Tmag < 13, all sky.
Slice 1 = nearest stars first."""
import pandas as pd
from astroquery.mast import Catalogs
cols=['ID','Tmag','Teff','rad','mass','logg','d','lumclass','contratio','disposition','GAIA','ra','dec','plx']
parts=[]
for lo,hi in [(0,20),(20,30),(30,40)]:
    r=Catalogs.query_criteria(catalog='Tic',d=[lo,hi],Teff=[2600,5200],Tmag=[0,13],objType='STAR').to_pandas()
    print(lo,hi,len(r),flush=True); parts.append(r[cols])
r=pd.concat(parts)
r=r[(r.lumclass=='DWARF')&(r.rad<0.9)&(r.disposition.isna()|(r.disposition==''))]
r=r.drop_duplicates('ID').sort_values('d')
r.to_csv('tic_raw.csv',index=False); print(len(r)); print(r[['Tmag','Teff','d','rad']].describe().T[['min','max']])
