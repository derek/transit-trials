# Gaia DR3 RV-scatter limit on a companion of TIC 4206066 itself (rv_method_used=1: radial_velocity_error =
# sqrt(pi/(2N)) * std(epoch RVs), +0.11 km/s floor in quadrature; Katz et al. 2023). Noise ignored -> conservative.
import numpy as np, json, os
out={}
for tic,N,e,Ms,Ps in [(4206066,33,0.22067308,0.606,{'3.18 d':3.182785,'11.13 d':11.13274}),(402710280,26,0.17079891,0.84,{'36.34 d':36.33986})]:
    std=np.sqrt(max(e**2-0.11**2,0))/np.sqrt(np.pi/(2*N)); rng=np.random.default_rng(3)
    def p_below(K,n=20000):
        ph=rng.uniform(0,1,(n,N)); v=K*np.sin(2*np.pi*ph); return np.mean(v.std(1,ddof=1)<std)
    Ks=np.arange(0.1,20,0.05); pb=np.array([p_below(K,4000) for K in Ks]); K99=float(Ks[np.argmax(pb<0.01)])
    r=dict(N=N,epoch_rv_std_kms=float(std),K_excluded_99_kms=K99)
    for lab,P in Ps.items():
        def K_of(mj): Mt=Ms+mj*9.546e-4; return 28.4329e-3*mj*Mt**(-2/3)*(P/365.25)**(-1/3)
        mj=np.arange(0.5,600,0.5); r[f'Mc_limit_Mjup_{lab}']=float(mj[np.argmax(np.array([K_of(m) for m in mj])>K99)])
        assert p_below(K_of(0.1/9.546e-4))<0.01 or P>30   # go-red: a 0.1 Msun companion on the short orbits must be excluded
    out[str(tic)]=r; print(tic,r)
json.dump(out,open(os.path.expanduser('~/work/out/rvlimit.json'),'w'),indent=1)
