# Own stellar parameters (Sun-like/F star route of the process guide): Gaia G + parallax + extinction
# + bolometric correction (Andrae et al. 2018) -> L; Teff (mean of TIC spectroscopic 6552 and Gaia GSP-Phot
# 6761, error covering both) -> R; mass from a main-sequence/subgiant relation M ~ L^(1/4) (+-15%)
# -> density. Monte Carlo over all inputs.
import numpy as np, json
rng=np.random.default_rng(0); N=200000
G=12.009082; eG=0.003
plx=1.241827+0.025; eplx=np.hypot(0.018834,0.010)  # Lindegren+2021 zero point ~-0.025 mas for G~12, +-0.01 systematic
AG=rng.normal(0.21,0.04,N)       # GSP-Phot A_G 0.2145; TIC E(B-V)=0.078 -> A_G~0.20; error covers both
Teff=rng.normal(6650,150,N)
p=rng.normal(plx,eplx,N); g=rng.normal(G,eG,N)
MG=g+5*np.log10(p/1000)+5-AG
dT=Teff-5772; BC=6.0e-02+6.731e-05*dT-6.647e-08*dT**2+2.859e-11*dT**3-7.197e-15*dT**4
Mbol=MG+BC; L=10**((4.74-Mbol)/2.5)
R=np.sqrt(L)/(Teff/5772)**2
M=np.clip(rng.normal(1.45,0.20,N),0.9,2.5)
rho=1.41*M/R**3
def q(a): return [float(np.percentile(a,16)),float(np.median(a)),float(np.percentile(a,84))]
out=dict(M_G=q(MG),L_sun=q(L),R_sun=q(R),M_sun=q(M),rho_cgs=q(rho),logg=q(np.log10(27420*M/R**2)),
         dist_pc=q(1000/p),inputs=dict(G=G,plx_corr=plx,eplx=eplx,AG='0.21+-0.04',Teff='6650+-150'),
         tic_values=dict(R=2.207,M=1.36,rho_cgs=0.12644*1.41))
print(json.dumps(out,indent=1)); json.dump(out,open('star.json','w'),indent=1)
