"""Slice 1: contamination < 0.1, closest to the south ecliptic pole first; drop stars already searched for
periodic dips (verdicts table, test search.screened, real data)."""
import sys, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
from astropy.coordinates import SkyCoord; import astropy.units as u
N=int(sys.argv[1])
r=pd.read_csv('tic_raw.csv'); r=r[r.contratio<0.1].copy()
c=SkyCoord(r.ra.values*u.deg,r.dec.values*u.deg); r['sep']=c.separation(SkyCoord(90*u.deg,-66.5607*u.deg)).deg
T=vd.table(); s=T[(T.test=='search.screened')]
if 'data_kind' in s: s=s[s.data_kind=='real']
prior=set(s.tic.astype(int)); r['prior_periodic']=r.ID.astype(int).isin(prior)
print(len(r),'after contratio;',r.prior_periodic.sum(),'already screened; samples:',s[s.tic.isin(set(r.ID))]['sample'].value_counts().to_dict())
r=r[~r.prior_periodic].sort_values('sep')
r.head(N).to_csv('sample.csv',index=False); r.iloc[N:].to_csv('not_yet_searched.csv',index=False)
print(len(r.head(N)), 'picked, max sep', r.head(N).sep.max(), len(r)-N, 'left')
