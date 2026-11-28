# Own stellar parameters for TIC 38699429 from 2MASS Ks + Gaia DR3 parallax (Monte Carlo).
# Radius: Mann et al. 2015 (MKs relation, 2.89% scatter). Mass: Mann et al. 2019 (n=5 polynomial, 2.2% scatter).
# Teff: interpolation of the Pecaut & Mamajek dwarf table in Gaia BP-RP and in MKs (independent of TIC).
import numpy as np, json
rng=np.random.default_rng(1); N=200000
plx=rng.normal(17.4177+0.02,0.0606,N)   # +0.02 mas: approx. Lindegren+2021 zero-point offset for a faint red star
K=rng.normal(12.409,0.027,N); d=1000/plx; MK=K-5*np.log10(d/10)
R=(1.9515-0.3520*MK+0.01680*MK**2)*rng.normal(1,0.0289,N)
x=MK-7.5; a=[-0.642,-0.208,-8.43e-4,7.87e-3,1.42e-4,-2.13e-4]
M=10**sum(c*x**i for i,c in enumerate(a))*rng.normal(1,0.022,N)
rho=M*1.989e33/(4/3*np.pi*(R*6.957e10)**3)
# Teff from Pecaut & Mamajek table
tab=[l.split() for l in open('../data/eem.txt') if l[:1]=='M' and len(l.split())>30 and l.split()[1].isdigit()][:14]
tt=np.array([float(r[1]) for r in tab]); bprp=np.array([float(r[11]) if r[11]!='...' else np.nan for r in tab]); mks=np.array([float(r[22]) for r in tab])
ok=np.isfinite(bprp)
T_col=np.interp(3.6246,bprp,tt[::1]) if False else float(np.interp(3.6246,bprp[ok],tt[ok]))
T_mk=float(np.interp(np.median(MK),mks,tt))
q=lambda v:(np.median(v),np.percentile(v,16),np.percentile(v,84))
out=dict(dist_pc=q(d),MKs=q(MK),R_Rsun=q(R),M_Msun=q(M),rho_cgs=q(rho),Teff_from_BPRP=T_col,Teff_from_MKs=T_mk)
# luminosity & HZ insolation for a/R from transit later
for k,v in out.items(): print(k,np.round(v,4))
json.dump(out,open('../data/stellar.json','w'),indent=1,default=float)
np.save('../data/stellar_samples.npy',np.c_[R[:20000],M[:20000],rho[:20000]])
