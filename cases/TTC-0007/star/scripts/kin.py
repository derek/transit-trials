import numpy as np, json
import astropy.units as u
from astropy.coordinates import SkyCoord, Galactic
ra,dec,plx,pmra,pmdec=66.18978863407786,-62.008455054461145,17.417658899529695,159.63981971668835,15.866514587608645
d=1000/plx
vt=4.74047*np.hypot(pmra,pmdec)/1000*d
# Bensby 2014 (A&A 562 A71, Table A.1 / eqs A1-A3): sigma U,V,W ; V_asym ; X fractions
pops={'thin':((35,20,16),-15,0.85),'thick':((67,38,35),-46,0.09),'halo':((160,90,90),-220,0.0015)}
sun=np.array([11.1,12.24,7.25])  # Schoenrich+2010 solar motion w.r.t. LSR
def uvw(rv):
    c=SkyCoord(ra=ra*u.deg,dec=dec*u.deg,distance=d*u.pc,pm_ra_cosdec=pmra*u.mas/u.yr,pm_dec=pmdec*u.mas/u.yr,radial_velocity=rv*u.km/u.s)
    g=c.galactic; v=g.velocity
    return np.array([v.d_x.to(u.km/u.s).value,v.d_y.to(u.km/u.s).value,v.d_z.to(u.km/u.s).value])+sun
def probs(v):
    f={}
    for k,(s,va,X) in pops.items():
        k_=1/((2*np.pi)**1.5*np.prod(s))
        f[k]=X*k_*np.exp(-v[0]**2/(2*s[0]**2)-(v[1]-va)**2/(2*s[1]**2)-v[2]**2/(2*s[2]**2))
    return f
rows=[]
for rv in range(-100,101,10):
    v=uvw(rv); p=probs(v); rows.append(dict(rv=rv,U=round(v[0],1),V=round(v[1],1),W=round(v[2],1),TD_D=float(p['thick']/p['thin'])))
    print(rows[-1])
# marginal over a plausible RV distribution: local M dwarf RVs ~ N(0, 30 km/s) (assumption)
rng=np.random.default_rng(0); rvs=rng.normal(0,30,4000)
r=np.array([ (lambda p:p['thick']/p['thin'])(probs(uvw(x))) for x in rvs[:800]])
print('vt',vt,'TD/D median',np.median(r),'frac TD/D>2 (thick-ish, Bensby)',np.mean(r>2),'frac <0.1 (thin)',np.mean(r<0.1))
json.dump(dict(vtan_kms=vt,dist_pc=d,rows=rows,rv_prior='normal(0,30) km/s, 800 draws',TD_D_median=float(np.median(r)),frac_gt2=float(np.mean(r>2)),frac_lt0p1=float(np.mean(r<0.1)),frac_lt1=float(np.mean(r<1)),frac_thin_lt0p5=float(np.mean(r<0.5)),frac_between_0p5_2=float(np.mean((r>=0.5)&(r<=2)))),open('kinematics.json','w'),indent=1)
