"""Spectroscopic numbers for TIC 167304040 from the one public GALAH DR3 spectrum (sobject 170115004701185).
Inputs: ccf_fit.json (two-component fit to the line profile, from ccf3.py), the eclipse fit and timing fit in
searches/settle-leads-2026-11-27/data/tic167304040/. Output: spectro.json."""
import json, numpy as np, sys
sys.path.insert(0,'../../../searches/settle-leads-2026-11-27/scripts/tic167304040')
from astropy.time import Time; from astropy.coordinates import SkyCoord, EarthLocation; import astropy.units as u
D='../../../searches/settle-leads-2026-11-27/data/tic167304040/'
C=json.load(open('ccf_fit.json')); E=json.load(open(D+'ebfit_167304040_v2.json')); S=json.load(open(D+'summary.json')); L=json.load(open(D+'ltte_fit.json'))
out={}
# 1. velocity separation of the two line systems, per band
seps={F:C[F]['fits']['2']['p'][3]-C[F]['fits']['2']['p'][0] for F in 'BVRI'}
sep=float(np.mean(list(seps.values()))); sep_sd=float(np.std(list(seps.values()),ddof=1))
out['sep_kms_by_band']=seps; out['sep_kms']=sep; out['sep_band_scatter']=sep_sd
out['strength_narrow']=float(np.mean([C[F]['fits']['2']['p'][2] for F in 'BVRI'])); out['strength_broad']=float(np.mean([C[F]['fits']['2']['p'][5] for F in 'BVRI']))
out['sigma_extra_narrow_by_band']={F:C[F]['fits']['2']['p'][1] for F in 'BVRI'}; out['sigma_extra_broad_by_band']={F:C[F]['fits']['2']['p'][4] for F in 'BVRI'}
# 2. orbital phase of the exposure
t=Time(57768.6210706019,format='mjd',scale='utc',location=EarthLocation.of_site('Siding Spring Observatory'))
sc=SkyCoord(98.0074772774895*u.deg,-67.84396198443331*u.deg)
btjd=(t.tdb+t.light_travel_time(sc)).jd-2457000.
P0=5.819133; T00=1549.199829
import ltte as LT
oc_min=float(LT.model(np.array(L['best']),np.array([btjd]))[0])   # eclipse timing offset at that date (minutes)
n=np.round((btjd-T00)/P0); tecl=T00+n*P0+oc_min/1440.
dt=btjd-tecl; out.update(btjd=float(btjd),oc_min_at_epoch=oc_min,days_from_primary_eclipse=float(dt),phase=float(dt/P0))
ecw,esw=E['ecosw'][0],E['esinw'][0]; e=float(np.hypot(ecw,esw)); w=float(np.arctan2(esw,ecw))
def M_of_nu(nu): 
    Ea=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2)); return Ea-e*np.sin(Ea)
def nu_of_M(M):
    Ea=M
    for _ in range(50): Ea=Ea-(Ea-e*np.sin(Ea)-M)/(1-e*np.cos(Ea))
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(Ea/2),np.sqrt(1-e)*np.cos(Ea/2))
res={}
for name,nu_e in (('primary_at_nu=pi/2-w',np.pi/2-w),('primary_at_nu=-pi/2-w',-np.pi/2-w)):   # both conventions for which star is eclipsed
    nu=nu_of_M(M_of_nu(nu_e)+2*np.pi*dt/P0); fac=abs(np.cos(nu+w)+e*np.cos(w))
    res[name]=dict(factor=float(fac),Ksum=float(sep/fac))
out['e_inner']=e; out['omega_deg']=float(np.degrees(w)); out['conventions']=res
cosi=E['cos_i'][0]; sini=np.sqrt(1-cosi**2)
f=S['f_m_Msun'] if 'f_m_Msun' in S else None
if f is None:
    A=L['best'][2]*60; asini=A*299792.458/1.495978707e8; f=asini**3/(L['best'][0]/365.25)**2
out['f_m_outer']=float(f)
def m3min(M12):
    m=np.linspace(0.05,5,200000); return float(m[np.argmin(np.abs(m**3/(M12+m)**2-f))])
MGobs=json.load(open(D+'luminosity_check.json'))['MG_observed']; out['MG_observed']=MGobs
rows=[]
for label,Ks in [(k,v['Ksum']) for k,v in res.items()]+[('gaia_sb2_K1+K2',72.19895+73.75820)]:
    for dK in (-3,0,3):   # +-3 km/s on the separation: band scatter 0.8, plus blending of the two profiles
        K=Ks+dK*(Ks/sep if 'gaia' not in label else 0) if dK else Ks
        M12=1.036149e-7*(1-e**2)**1.5*K**3*P0/sini**3
        a=(M12*(P0/365.25)**2)**(1/3)*215.032; rs=E['r1_plus_r2'][0]; k=E['k'][0]; J=E['J'][0]
        R1=rs*a/(1+k); R2=rs*a*k/(1+k); Teff=6438.
        Lp=R1**2*(Teff/5772)**4+R2**2*(Teff*J**0.25/5772)**4; MGp=4.74-2.5*np.log10(Lp)
        m3=m3min(M12); a3=(L['best'][2]*60*299792.458/1.495978707e8); Kpair=2*np.pi*a3/((L['best'][0]/365.25)*np.sqrt(1-L['best'][3]**2))*4.74047
        rows.append(dict(source=label,dsep=dK,Ksum=float(K),M12=float(M12),a_Rsun=float(a),R1=float(R1),R2=float(R2),vsync1=float(2*np.pi*R1*695700/(P0*86400)),vsync2=float(2*np.pi*R2*695700/(P0*86400)),L_pair=float(Lp),extra_light_fraction_of_pair_from_gaia=float(10**(-0.4*(MGobs-MGp))-1),m3_min=m3,K_pair_outer_kms=float(Kpair),K3_outer_kms_if_min_mass=float(Kpair*M12/m3)))
        if 'gaia' in label: break
out['rows']=rows
json.dump(out,open('spectro.json','w'),indent=1); print(json.dumps(out,indent=1))
