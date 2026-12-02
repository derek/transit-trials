import pandas as pd, numpy as np, glob
from scipy.spatial import cKDTree
e=pd.read_parquet('edgeon.parquet')
dt=-17.5
dec0=e.dec+e.pmdec.fillna(0)*dt/3.6e6; ra0=e.ra+e.pmra.fillna(0)*dt/3.6e6/np.cos(np.radians(e.dec))
tl=pd.concat([pd.read_csv(f,comment='#',header=None,names=['tic','ra','dec']).assign(sec=int(f[-8:-4])) for f in sorted(glob.glob('tl/s*.csv'))])
g=tl.groupby('tic').agg(ra=('ra','first'),dec=('dec','first'),nsec=('sec','nunique')).reset_index()
xyz=lambda ra,dec: np.c_[np.cos(np.radians(dec))*np.cos(np.radians(ra)),np.cos(np.radians(dec))*np.sin(np.radians(ra)),np.sin(np.radians(dec))]
dd,ii=cKDTree(xyz(g.ra.values,g.dec.values)).query(xyz(ra0.values,dec0.values)); sep=dd*206265
e['sep']=sep; e['tic']=np.where(sep<2,g.tic.values[ii],-1); e['nsec']=np.where(sep<2,g.nsec.values[ii],0)
print(len(g),'spoc targets'); print((sep<2).sum(),'matched <2"', np.percentile(sep[sep<2],[50,90,99]))
e[e.tic>0].to_csv('edgeon_spoc.csv',index=False)
