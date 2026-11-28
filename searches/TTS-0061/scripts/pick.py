import sys, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd
r=pd.read_csv('tic_raw.csv')
from astropy.coordinates import SkyCoord; import astropy.units as u
c=SkyCoord(r.ra.values*u.deg,r.dec.values*u.deg); nep=SkyCoord(270*u.deg,66.5607*u.deg)
r['sep']=c.separation(nep).deg
r=r[(r.contratio<0.2)].copy()
print(len(r), 'after contratio')
for s in (4,6,8,10,12): print(s,(r.sep<s).sum())
v=vd.load() if hasattr(vd,'load') else None
print(type(v), getattr(v,'shape',None)); print([x for x in dir(vd) if not x.startswith('_')])
T=vd.table()
print(T.shape, T.columns.tolist())
ids=set(r.ID.astype(int))
sub=T[T.tic.isin(ids)] if 'tic' in T else T[T.star.isin(ids)]
print(len(sub), sub.groupby('test').tic.nunique().sort_values().tail(15))
print(sub.groupby('sample').tic.nunique())
kd=set(T[(T['sample']=='K-dwarfs')&(T.test=='search.screened')].tic)
r['prior_periodic']=r.ID.isin(kd)
s=r[(r.sep<6)].sort_values('sep')
print(len(s), s.prior_periodic.sum())
s.to_csv('cand6.csv',index=False)
