"""Posterior sampling of the photodynamical model (emcee). Walkers start in a small ball from the
least-squares covariance. Usage: mcmc.py <tag> <seconds budget> [resume]"""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, emcee, photodyn as PD, fitlc as F, priors as PR
from multiprocessing import Pool
m=F.m; N=PD.NAMES; m.u=(0.47,0.19)
best=json.load(open(WORK+'/fit_best.json')); base=np.array([best[n] for n in N])
sc=np.array([F.SC[n] for n in N]); lo=np.array([F.LO[n] for n in N]); hi=np.array([F.HI[n] for n in N])
S2=best['chi2']/(len(m.t)-len(N))      # error inflation so that reduced chi2 = 1
def lnp(u):
    p=base+u*sc
    if np.any(p<=lo) or np.any(p>=hi): return -np.inf
    if p[N.index('h1')]**2+p[N.index('k1')]**2>0.9 or p[N.index('h2')]**2+p[N.index('k2')]**2>0.9: return -np.inf
    try: r=m.resid(p)
    except Exception: return -np.inf
    v=-0.5*(np.sum(r*r)/S2+np.sum(PR.prior(p,N)**2))
    return v if np.isfinite(v) else -np.inf
if __name__=='__main__':
    tag=sys.argv[1]; budget=float(sys.argv[2]); nd=len(N); nw=40; t0=time.time()
    fn=WORK+f'/chain_{tag}.npz'
    with Pool(4) as pool:
        if len(sys.argv)>3:
            z=np.load(fn); chain=list(z['chain']); lps=list(z['lp']); p0=chain[-1]
        else:
            # Jacobian covariance at the best fit
            def fu(u): return np.concatenate([m.resid(base+u*sc)/np.sqrt(S2),PR.prior(base+u*sc,N)])
            f0=fu(np.zeros(nd)); J=np.array([fu(np.eye(nd)[i]*1e-3) for i in range(nd)]).T
            J=(J-f0[:,None])/1e-3; cov=np.linalg.inv(J.T@J); L=np.linalg.cholesky(cov)
            print('lsq sigma:',dict(zip(N,np.round(np.sqrt(np.diag(cov))*sc,5))),flush=True)
            np.save(WORK+'/lsq_cov.npy',cov)
            rng=np.random.default_rng(1); p0=[]
            while len(p0)<nw:
                u=0.5*L@rng.standard_normal(nd)
                if np.isfinite(lnp(u)): p0.append(u)
            p0=np.array(p0); chain=[]; lps=[]
        s=emcee.EnsembleSampler(nw,nd,lnp,pool=pool,moves=[(emcee.moves.DEMove(),0.7),(emcee.moves.DESnookerMove(),0.3)])
        state=p0; n=0
        while time.time()-t0<budget:
            state=s.run_mcmc(state,10,progress=False); n+=10
            chain.extend(s.get_chain()[-10:]); lps.extend(s.get_log_prob()[-10:])
            acc=s.acceptance_fraction; s.reset()   # keep only the last 10 steps in the sampler; without this a long run fills the memory
            np.savez(fn,chain=np.array(chain),lp=np.array(lps),base=base,sc=sc)
            if n%100==0: print(n,'steps',round(time.time()-t0),'s acc',round(float(np.mean(acc)),3),'max lp',round(np.max(lps[-1]),1),flush=True)
    print('done',len(chain),'steps total')
