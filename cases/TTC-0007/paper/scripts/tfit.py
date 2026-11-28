# Exposure-integrated transit fit of TIC 38699429.01 on own PSF photometry (falsify/data/lc_psf_det.npz).
# Free: T0, P, k=Rp/R*, b, log10(rho*), q1, q2 (Kipping), jitter per cadence group. No stellar-density prior,
# so the transit-derived density can be compared with the independent 2MASS+Gaia value (stellar.py).
import numpy as np, batman, emcee, json, sys
from scipy.optimize import minimize
z=np.load('../../falsify/data/lc_psf_det.npz'); t,f,e,s=z['t'],z['f'],z['e'],z['s']
P0,T00,D=11.718181,1329.5262,1.40/24
ph=(((t-T00)/P0+0.5)%1-0.5)*P0; w=np.abs(ph)<4*D; t,f,e,s=t[w],f[w],e[w],s[w]
grp=np.where(s<=13,0,np.where(s<=55,1,2)); texp=[30/1440,10/1440,200/86400]
pm=batman.TransitParams(); pm.per=P0; pm.t0=T00; pm.rp=0.16; pm.a=70; pm.inc=89.9; pm.ecc=0; pm.w=90; pm.u=[0.2,0.4]; pm.limb_dark='quadratic'
Ms=[(grp==g, batman.TransitModel(pm,t[grp==g],supersample_factor=[15,5,1][g],exp_time=texp[g])) for g in range(3)]
G=6.674e-8
def model(p):
    t0,P,k,b,lr,q1,q2=p[:7]
    ar=(10**lr*G*(P*86400)**2/(3*np.pi))**(1/3)
    pm.t0=t0; pm.per=P; pm.rp=k; pm.a=ar; pm.inc=np.degrees(np.arccos(b/ar))
    sq=np.sqrt(q1); pm.u=[2*sq*q2, sq*(1-2*q2)]
    out=np.ones(len(t))
    for m,M in Ms: out[m]=M.light_curve(pm)
    return out
def lnp(p):
    t0,P,k,b,lr,q1,q2,j0,j1,j2=p
    if not(0<k<0.5 and 0<=b<1+k and 0<q1<1 and 0<q2<1 and -1<lr<3 and all(0<=j<0.05 for j in (j0,j1,j2))): return -np.inf
    sig2=e**2+np.array([j0,j1,j2])[grp]**2
    r=f-model(p); return -0.5*np.sum(r*r/sig2+np.log(sig2))
if __name__=='__main__':
    p0=np.array([T00,P0,0.165,0.3,np.log10(42),0.36,0.3,0.001,0.001,0.001])
    r=minimize(lambda p:-lnp(p),p0,method='Nelder-Mead',options=dict(maxiter=6000,xatol=1e-8,fatol=1e-4))
    print('ML',r.x,-r.fun)
    nw=40; sc=np.array([3e-4,3e-6,3e-3,0.05,0.03,0.03,0.03,1e-4,1e-4,1e-4])
    pos=r.x+sc*np.random.randn(nw,10); pos[:,3]=np.abs(pos[:,3]); pos[:,7:]=np.abs(pos[:,7:])
    S=emcee.EnsembleSampler(nw,10,lnp); S.run_mcmc(pos,int(sys.argv[1]) if len(sys.argv)>1 else 6000,progress=False)
    ch=S.get_chain(discard=S.iteration//3,flat=True,thin=5); np.save('../data/tfit_chain.npy',ch)
    try: print('tau',S.get_autocorr_time(quiet=True))
    except Exception as ex: print(ex)
    q=lambda v:[float(np.median(v)),float(np.percentile(v,16)),float(np.percentile(v,84))]
    names=['t0','P','k','b','log_rho','q1','q2','jit30','jit10','jit200']
    res={n:q(ch[:,i]) for i,n in enumerate(names)}
    k,b,lr=ch[:,2],ch[:,3],ch[:,4]; res['rho_cgs']=q(10**lr); res['depth_k2']=q(k**2)
    res['frac_grazing(b>1-k)']=float(np.mean(b>1-k)); res['b_97.7']=float(np.percentile(b,97.7))
    ar=(10**lr*G*(ch[:,1]*86400)**2/(3*np.pi))**(1/3); res['a_R']=q(ar)
    inc=np.arccos(b/ar); T14=ch[:,1]/np.pi*np.arcsin(np.sqrt((1+k)**2-b**2)/ar/np.sin(inc))*24; res['T14_h']=q(T14)
    print(json.dumps(res,indent=1)); json.dump(res,open('../data/tfit.json','w'),indent=1)
