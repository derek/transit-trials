"""Q-0012: are known planets inside the Holman-Wiegert stable zone of their stellar companion?
Rules written BEFORE seeing results (README):
 companion = Gaia DR3 neighbour, parallax S/N>5, parallax within 3 sigma of host, projected sep <= 2000 AU,
   tangential velocity difference < 2*v_esc(s)+0.5 km/s (v_esc=42.1*sqrt(M/s_AU) km/s, M=m1+m2).
 m2 = m1 * 10^(-0.1*(G2-G1)) clipped to [0.08, 3] m1 (rough mass-luminosity), m1 = NASA st_mass (else 1.0).
 a_crit = s * (0.464 - 0.380*mu), mu=m2/(m1+m2), circular companion orbit (e_b=0), s = projected separation.
 ratio = pl_orbsmax / a_crit.  Lead-for-catalogue-check if ratio > 1 (S-type only; planets around a close pair not tested).
"""
import pandas as pd, numpy as np
rng=np.random.default_rng(12)
ps=pd.read_csv('data/ps.csv'); ps['gid']=pd.to_numeric(ps.gaia_dr3_id.str.replace('Gaia DR3 ',''),errors='coerce')
H=pd.read_csv('data/hosts_gaia.csv').rename(columns={'source_id':'hid'}); N=pd.read_csv('data/nbrs_all.csv')
N=N[N.source_id!=N.hid].merge(H[['hid','ra','dec','parallax','parallax_error','pmra','pmdec','phot_g_mean_mag']],on='hid',suffixes=('','_h'))
cosd=np.cos(np.radians(N.dec_h))
N['sep_as']=np.hypot((N.ra-N.ra_h)*cosd,N.dec-N.dec_h)*3600
N['s_au']=N.sep_as*1000/N.parallax_h
N=N[(N.s_au<=2000)&(N.s_au>0.5)]
N=N[(abs(N.parallax-N.parallax_h)<3*np.hypot(N.parallax_error,N.parallax_error_h))]
N['dv']=4.74*np.hypot(N.pmra-N.pmra_h,N.pmdec-N.pmdec_h)/N.parallax_h
m=N.merge(ps.drop_duplicates('gid')[['gid','st_mass']],left_on='hid',right_on='gid',how='left'); m['m1']=m.st_mass.fillna(1.0)
m['m2']=np.clip(m.m1*10**(-0.1*(m.phot_g_mean_mag-m.phot_g_mean_mag_h)),0.08*m.m1/m.m1*1,3*m.m1)
m['m2']=np.clip(m.m2,0.08,3*m.m1)
m['vesc']=42.1*np.sqrt((m.m1+m.m2)/m.s_au)
m=m[m.dv<2*m.vesc+0.5].copy()
m['mu']=m.m2/(m.m1+m.m2); m['acrit']=m.s_au*(0.464-0.380*m.mu)
m=m.sort_values('s_au').drop_duplicates(['hid'])  # closest companion limits the planet most
m.to_csv('data/companions.csv',index=False)
P=ps.merge(m[['hid','source_id','s_au','mu','acrit','dv','phot_g_mean_mag','phot_g_mean_mag_h']],left_on='gid',right_on='hid',how='left')
P['has_comp']=P.hid.notna(); P['ratio']=P.pl_orbsmax/P.acrit
P.to_csv('data/results.csv',index=False)
T=P[P.has_comp&P.ratio.notna()]
print('planets',len(P),'with Gaia id',P.gid.notna().sum(),'host with companion<=2000AU',P.has_comp.sum(),'testable (a known)',len(T))
print('ratio>1:',(T.ratio>1).sum(),'ratio>0.5:',(T.ratio>0.5).sum())
print(T[T.ratio>0.5].sort_values('ratio',ascending=False)[['pl_name','sy_snum','pl_orbsmax','s_au','acrit','ratio','mu','dv']].head(40).to_string())
# control: shuffle companions among all hosts that have a planet with known a
rates=[]
pool=T[['s_au','mu']].values
A=P[P.pl_orbsmax.notna()&P.gid.notna()].pl_orbsmax.values
for i in range(1000):
    k=rng.choice(len(pool),len(T)); sh=pool[k]; ac=sh[:,0]*(0.464-0.380*sh[:,1])
    a=rng.choice(A,len(T)); rates.append((a/ac>1).mean())
print('shuffle control: planets with random companion + random planet orbit, frac ratio>1: mean %.4f  95%% %.4f-%.4f'%(np.mean(rates),*np.percentile(rates,[2.5,97.5])))
# planted fakes
for f in (0.5,0.8,1.2,1.5): print('planted fake at',f,'x a_crit: flagged',(f*T.acrit/T.acrit>1).mean())
# known answers
for nm in ('gam 1 Cep b','gam Cep b','55 Cnc e','HD 41004 B b','HD 196885 A b','16 Cyg B b','Kepler-444 b','HD 188753 A b'):
    r=P[P.pl_name.str.contains(nm.replace('gam ','gam ').split()[0]+' ',regex=False)&P.pl_name.str.contains(nm.split()[-1])]
    if len(r): print(r[['pl_name','pl_orbsmax','s_au','acrit','ratio']].to_string(header=False))
