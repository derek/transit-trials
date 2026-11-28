# Gaia DR3 RV-scatter limit on a companion orbiting the target itself.
# For rv_method_used=1, radial_velocity_error = sqrt(pi/(2N)) * std(epoch RVs) (+0.11 km/s floor in quadrature;
# Katz et al. 2023) -> std of the N=15 epoch RVs. A circular orbit with semi-amplitude K, sampled at 15 random
# phases (noise ignored: conservative), must not exceed that std. Find K excluded at 99% and convert to mass.
import numpy as np, json
N=15; e=2.01983; std=np.sqrt(max(e**2-0.11**2,0))/np.sqrt(np.pi/(2*N))
rng=np.random.default_rng(3)
def p_below(K,n=20000):
    ph=rng.uniform(0,1,(n,N)); v=K*np.sin(2*np.pi*ph); return np.mean(v.std(1,ddof=1)<std)
Ks=np.arange(2,40,0.25); pb=np.array([p_below(K) for K in Ks]); K99=float(Ks[np.argmax(pb<0.01)])
P=2.6812207710; Ms=1.45
# K [km/s] = 28.4329/sqrt(1-e^2) * (Mc sin i / Mjup) * (Mtot/Msun)^(-2/3) * (P/1 yr)^(-1/3) * 1e-3
def K_of(Mc_jup): Mt=Ms+Mc_jup*9.546e-4; return 28.4329e-3*Mc_jup*Mt**(-2/3)*(P/365.25)**(-1/3)
mj=np.arange(1,400,0.5); Mlim=float(mj[np.argmax(np.array([K_of(m) for m in mj])>K99)])
out=dict(epoch_rv_std_kms=float(std),N=N,K_excluded_99_kms=K99,Mc_sini_limit_Mjup=Mlim,Mc_limit_Msun=Mlim*9.546e-4,
         K_for_0p08Msun=float(K_of(0.08/9.546e-4)),K_for_0p3Msun=float(K_of(0.3/9.546e-4)),
         note='noise ignored, so the limit is conservative; sin i ~1 for a transiting/grazing orbit')
print(json.dumps(out,indent=1)); json.dump(out,open('rvlimit.json','w'),indent=1)
# go-red check: a 0.3 Msun companion (K~33 km/s) must be excluded
assert p_below(K_of(0.3/9.546e-4))<0.01
