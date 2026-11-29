"""Astrometric (wobble) companion masses from Gaia NSS orbits (Thiele-Innes elements).
a0 [mas] photocentre semi-major axis; a1 = a0/parallax [AU]; dark-companion mass from
a1^3/P^2 = M2^3/(M1+M2)^2 (M in Msun, P in yr). M1 from absolute G via an approximate
main-sequence table (Pecaut & Mamajek-like, +-10%; replace with DR4 FLAME masses).
If the companion is luminous, the photocentre wobble is smaller and M2 is underestimated."""
import numpy as np, pandas as pd
from scipy.optimize import brentq
MG = np.array([0.5,1.5,2.5,3.5,4.3,4.7,5.2,5.8,6.5,7.3,8.0,8.8,9.6,10.5,11.5,12.5,13.5,14.5,15.5])
MS = np.array([2.3,1.9,1.5,1.25,1.05,1.0,.93,.85,.76,.68,.60,.52,.45,.35,.25,.17,.12,.10,.085])
def thiele_innes(A,B,F,G):
    u=(A*A+B*B+F*F+G*G)/2; v=A*G-B*F
    a0=np.sqrt(u+np.sqrt(u*u-v*v))
    # inclination: cos i = v / a0^2  (Binnendijk)
    inc=np.degrees(np.arccos(np.clip(v/a0**2,-1,1)))
    return a0,inc
def m1_from_MG(mg): return np.interp(mg, MG, MS, left=np.nan, right=np.nan)
def m2(a1,Pyr,M1):
    f=a1**3/Pyr**2
    try: return brentq(lambda x: x**3/(M1+x)**2-f, 1e-6, 10)
    except Exception: return np.nan
def run(df):
    a0,inc=thiele_innes(df.a_thiele_innes,df.b_thiele_innes,df.f_thiele_innes,df.g_thiele_innes)
    df=df.assign(a0_mas=a0,inc_deg=inc,a1_au=a0/df.parallax,P_yr=df.period/365.25)
    df['MG']=df.phot_g_mean_mag+5*np.log10(df.parallax/100)
    df['M1']=m1_from_MG(df.MG)
    df['M2_msun']=[m2(a,p,m) if m==m else np.nan for a,p,m in zip(df.a1_au,df.P_yr,df.M1)]
    df['M2_mjup']=df.M2_msun*1047.6
    # relative error on a0 by Monte Carlo of Thiele-Innes errors
    rs=np.random.default_rng(0); sig=[]
    for _,r in df.iterrows():
        s=[thiele_innes(*(rs.normal([r.a_thiele_innes,r.b_thiele_innes,r.f_thiele_innes,r.g_thiele_innes],
              [r.a_thiele_innes_error,r.b_thiele_innes_error,r.f_thiele_innes_error,r.g_thiele_innes_error],(300,4)).T))[0]]
        sig.append(np.std(s[0])/r.a0_mas)
    df['a0_relerr']=sig
    return df
if __name__=='__main__':
    import sys
    d=run(pd.read_csv(sys.argv[1])); d.to_csv(sys.argv[2],index=False)
    print(len(d), 'orbits;', (d.M2_mjup<13).sum(),'below 13 MJ;', ((d.M2_mjup>=13)&(d.M2_mjup<80)).sum(),'13-80 MJ (brown dwarf range)')
