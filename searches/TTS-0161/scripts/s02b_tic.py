import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
s=pd.read_csv('rvoi_sb1.csv'); s=s[s.in_scope].reset_index(drop=True)
t=Catalogs.query_criteria(catalog='TIC',GAIA=[str(x) for x in s.source_id]).to_pandas()
t['source_id']=t.GAIA.astype('int64')
t=t[['source_id','ID','Tmag','Teff','rad','mass','logg','contratio','ra','dec','objType','disposition']].rename(columns={'ID':'tic','ra':'tic_ra','dec':'tic_dec'})
t=t[t.disposition.fillna('')!='DUPLICATE'] if 'disposition' in t else t
s=s.merge(t,on='source_id',how='left')
dt=-17.5
dec0=s.dec+s.pmdec*dt/3.6e6; ra0=s.ra+s.pmra*dt/3.6e6/np.cos(np.radians(s.dec))
s['tic_sep']=3600*np.hypot((s.tic_ra-ra0)*np.cos(np.radians(dec0)),s.tic_dec-dec0)
s['tic_status']=np.where(s.tic.isna(),'no TIC with this Gaia id',np.where(s.tic_sep<1.5,'measured','far'))
s.to_csv('sample.csv',index=False)
print(s.tic_status.value_counts()); print(s[['gaia_candidate_id','known_system','tic','tic_sep','Tmag','Teff','rad','mass','period','semi_amplitude_primary']].to_string())
