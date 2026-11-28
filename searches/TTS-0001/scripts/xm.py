import pandas as pd, numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
d=pd.read_csv('bls.csv')
d=d[d.depth.notna()].copy()
# own SNR: depth / (noise/sqrt(n_in_transit)); n_in = n * dur/P (30-min bins)
nin=d.n*np.minimum(d.dur/d.P,1)
d['snr2']=d.depth/(d.noise/np.sqrt(nin))
vsx=pd.read_csv('vsx.csv'); gv=pd.read_csv('gaia_vari.csv')
toi=pd.read_csv('toi.csv'); ebs=set(int(x) for x in open('tessebs_tic.txt'))
c=SkyCoord(d.ra.values*u.deg,d.dec.values*u.deg)
def near(cat,ra,de,r):
    cc=SkyCoord(cat[ra].values*u.deg,cat[de].values*u.deg); i,s,_=c.match_to_catalog_sky(cc); return i,s.arcsec<r
i,m=near(vsx,'ra','dec',21*2)  # within 2 TESS pixels
d['vsx']=np.where(m,vsx.name.values[i]+' '+vsx.variability_type.astype(str).values[i]+' P='+vsx.period.astype(str).values[i],'')
d['vsx_sep']=np.where(m,c.separation(SkyCoord(vsx.ra.values[i]*u.deg,vsx.dec.values[i]*u.deg)).arcsec,np.nan)
i,m=near(gv,'ra','dec',42)
d['gaiavar']=np.where(m,gv.best_class_name.values[i],'')
d['toi']=d.tic.isin(toi['TIC ID'])
d['tessEB']=d.tic.isin(ebs)
d.to_csv('xm.csv',index=False)
cand=d[(d.snr2>15)&(d.sde>7)].sort_values('snr2',ascending=False)
print(len(d),len(cand))
new=cand[(cand.vsx=='')&(cand.gaiavar=='')&(~cand.toi)&(~cand.tessEB)]
pd.set_option('display.width',250)
cols=['tic','tmag','P','depth','dur','snr2','sde','depth_odd','depth_even','depth_half','lsP','lsA']
print(cand[['tic','tmag','P','depth','snr2','vsx','gaiavar','toi','tessEB']].head(40).to_string())
print('NEW',len(new)); print(new[cols].to_string())
