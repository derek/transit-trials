"""Sample for the DR4 self-lensing search (slice 1). Same rules as TTS-0067/scripts/s01_select.py, on Gaia DR4:
DR4 nss_two_body_orbit (bulk Parquet, all 1,788 files): solution_type Orbital or AstroSpectroSB1, period 10-1000 d,
parallax > 5 sigma, DR4 Campbell inclination 80-100 deg, significance > 10 -> edgeon.parquet.
TESS-SPOC full-frame target lists (sectors 1-86) matched by position within 2" (DR4 J2017.5 moved back to J2000
with proper motion) -> edgeon_spoc.csv. G and BP-RP from the TIC (MAST, ticinfo.csv; DR4 photometry not in the
orbit table). Main-sequence cut, M1 from M_G, AMRF > luminous-companion limit, as TTS-0067."""
import pandas as pd, numpy as np
e=pd.read_csv('edgeon_spoc.csv'); t=pd.read_csv('ticinfo.csv').rename(columns={'ID':'tic'})
d=e.merge(t,on='tic',how='left')
d['bp_rp']=d.gaiabp-d.gaiarp; d['phot_g_mean_mag']=d.GAIAmag
d['MG']=d.phot_g_mean_mag+5*np.log10(d.parallax/100)
ms=(d.MG>4.5*d.bp_rp-1.5)&(d.MG<4.5*d.bp_rp+2.5)&(d.MG>1)&(d.MG<13)
d['M1']=np.interp(d.MG,[1,2,3,4,4.7,5.5,6.3,7,8,9,10,11,12,13],[2.0,1.6,1.35,1.13,1.0,0.9,0.8,0.72,0.6,0.5,0.42,0.3,0.22,0.16])
d['AMRF']=d.A/d.M1**(1/3)
lum=lambda m:m**3.5
def limit(M1):
    q=np.linspace(0.01,1.5,600); M2=q*M1
    one=q/(1+q)**(2/3)-lum(M2)/(lum(M1)+lum(M2))*(1+q)**(1/3)
    pair=q/(1+q)**(2/3)-2*lum(M2/2)/(lum(M1)+2*lum(M2/2))*(1+q)**(1/3)
    return max(one.max(),pair.max())
lim=limit(1.0); d['lim']=lim
s=d[ms&(d.AMRF>d.lim)].copy()
m2=np.linspace(0.01,30,30000)
s['M2dark']=[m2[np.argmin(abs(m2/(r.M1+m2)**(2/3)-r.A))] for r in s.itertuples()]
print('edge-on with SPOC LC and A>0.21:',len(d),' main sequence:',int(ms.sum()),' AMRF>lim:',len(s), ' no BP-RP:',int(d.bp_rp.isna().sum()))
print(s.M2dark.describe()); print(s.period.describe()); print(s.phot_g_mean_mag.describe())
s.sort_values('phot_g_mean_mag').to_csv('sample_all.csv',index=False)
