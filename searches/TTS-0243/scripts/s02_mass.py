"""Gaia companion mass (dark-companion lower bound) for giant TOIs whose Gaia orbit has the TOI's own period. python3 -I s02_mass.py"""
import pandas as pd, numpy as np
D='../data/'; d=pd.read_csv(D+'toi_x_orbits.csv')
t=pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-07.csv').drop_duplicates('TOI')
t=t.set_index('TOI')
d['match']=(abs(d.period/d.toi_per-1)<0.02)
m=d[d.match].copy()
m['R']=m.toi.map(t['Stellar Radius (R_Sun)']); m['logg']=m.toi.map(t['Stellar log(g) (cm/s^2)']); m['disp']=m.toi.map(t['TFOPWG Disposition'])
m['M1']=(10**m.logg*(m.R*6.957e10)**2/6.674e-8)/1.989e33
a1=m.semi_major_axis/m.parallax   # AU
Py=m.period/365.25
f=a1**3/Py**2                      # M2^3/(M1+M2)^2 in Msun
def solve(f,M1):
    if not np.isfinite(f) or not np.isfinite(M1): return np.nan
    x=0.001
    for _ in range(200): x=(f*(M1+x)**2)**(1/3)
    return x
m['M2_dark_MJ']=[solve(a,b)*1047.6 for a,b in zip(f,m.M1)]
m['a1_over_toi_orbit']=a1
m['kind']=np.where(m.solution_type.str.startswith('AstroSpectro'),'with Gaia speeds','astrometry only')
m['verdict']=np.where(m.M2_dark_MJ.isna(),'unmeasured (no star mass)',np.where(m.M2_dark_MJ>80,'star-sized (>80 MJ)',np.where(m.M2_dark_MJ>13,'brown-dwarf-sized (13-80 MJ)','planet-sized (<13 MJ)')))
m=m.sort_values(['toi','significance'],ascending=[True,False]).drop_duplicates('toi')
m[['toi','tic','disp','toi_per','toi_rp','solution_type','period','semi_major_axis','parallax','significance','M1','M2_dark_MJ','verdict']].to_csv('../results.csv',index=False)
pd.set_option('display.width',250); print(m[['toi','disp','toi_per','toi_rp','solution_type','significance','M1','M2_dark_MJ','verdict']].to_string())
print(m.verdict.value_counts()); print(m.groupby('disp').size())
