"""Brightness check: star sizes from the two-star eclipse fit + Kepler's law -> predicted brightness of the pair;
compare with Gaia's measured brightness at Gaia's distance. Extra light = third star."""
import json, numpy as np, sys
fn=sys.argv[1] if len(sys.argv)>1 else 'ebfit_167304040_v2.json'
E=json.load(open(fn)); S=json.load(open('summary.json'))
rs=E['r1_plus_r2'][0]; k=E['k'][0]; J=E['J'][0]; L3=E['L3'][0]
P=5.819133/365.25; Teff=6438.0; out=dict(fit=fn,r1_plus_r2=rs,k=k,J=J,L3_fraction_of_pair=L3)
rows=[]
for M12 in (2.4,2.6,2.8,3.0):
    a=(M12*P**2)**(1/3)*215.032    # solar radii
    R1=rs*a/(1+k); R2=rs*a*k/(1+k)
    T2=Teff*J**0.25
    Lpair=R1**2*(Teff/5772)**4+R2**2*(T2/5772)**4
    MG_pair=4.74-2.5*np.log10(Lpair)-0.0   # bolometric correction ~0 at 6400 K in G (|BC_G| < 0.05)
    rows.append(dict(M12=M12,a_Rsun=a,R1=R1,R2=R2,L_pair=Lpair,MG_pair=MG_pair))
AG=0.05  # E(B-V) 0.019 (Tang+2025) x ~2.7
MG_obs=S['M_G_no_extinction']-AG
for r in rows:
    r['extra_light_fraction_of_pair_from_gaia']=10**(-0.4*(MG_obs-r['MG_pair']))-1
out['MG_observed']=MG_obs; out['rows']=rows
out['note']='Third light needed by Gaia brightness vs third light the eclipse fit wants (L3, as a fraction of the pair\'s light). Teff 6438 K (Gaia GSP-Phot, blended); A_G 0.05 from E(B-V) 0.019.'
json.dump(out,open('luminosity_check.json','w'),indent=1); print(json.dumps(out,indent=1))
