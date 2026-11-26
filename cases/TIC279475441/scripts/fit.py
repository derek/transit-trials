# Free-density transit fit (no stellar prior). batman, exposure-integrated per cadence group,
# phase-binned to 2 min per group (strictly periodic model), one jitter term per group.
# usage: python3 fit.py <src> [nsteps] [rho_prior]  -> fit_<src>[_rhoprior].json, chain_*.npy
# rho_prior: 'none' (default, free density) or 'star' (Gaussian prior from star.json: our own measured density)
import numpy as np, batman, emcee, json, sys
from scipy.optimize import minimize
src=sys.argv[1]; nsteps=int(sys.argv[2]) if len(sys.argv)>2 else 6000
prior=sys.argv[3] if len(sys.argv)>3 else 'none'; tag=src+('' if prior=='none' else '_rhoprior')
if prior=='star':
    _q=json.load(open('star.json'))['rho_cgs']; RHO_MU=_q[1]; RHO_SD=(_q[2]-_q[0])/2
P0=2.6812207710; T00=2460931.895775-2457000
U=[0.24,0.30]   # quadratic LD, TESS band, Teff~6600 K, logg~3.9 (Claret 2017 table, rounded)
z=np.load(f'lc_{src}.npz'); t,f,c=z['t'],z['f'],z['cad']
x=(((t-T00)/P0+0.5)%1-0.5)*P0; w=np.abs(x)<0.35; x,f,c=x[w],f[w],c[w]
groups=[]
for cad in [0.0208333,0.0069444,0.0023148]:
    m=np.abs(c-cad)<2e-4
    if m.sum()<100: continue
    bw=2/1440; b=np.round(x[m]/bw).astype(int); u_,iv=np.unique(b,return_inverse=True)
    n=np.bincount(iv); xb=np.bincount(iv,x[m])/n; fb=np.bincount(iv,f[m])/n
    sd=np.std(f[m][np.abs(x[m])>0.15]); eb=sd/np.sqrt(n)
    pm=batman.TransitParams(); pm.t0=0; pm.per=P0; pm.rp=0.03; pm.a=4; pm.inc=80; pm.ecc=0; pm.w=90; pm.u=U; pm.limb_dark='quadratic'
    M=batman.TransitModel(pm,xb,supersample_factor=max(int(round(cad/0.0007)),1),exp_time=cad)
    groups.append(dict(cad=cad,x=xb,f=fb,e=eb,M=M,pm=pm,npts=int(m.sum())))
    print('group cad %.0fs: %d points -> %d bins, sd %.0f ppm'%(cad*86400,m.sum(),len(xb),sd*1e6))
G=6.674e-8
def unpack(p):
    dt,k,lrho,b,f0=p[:5]; lj=p[5:]
    rho=10**lrho; ar=(G*rho*(P0*86400)**2/(3*np.pi))**(1/3)
    return dt,k,rho,ar,b,f0,lj
def lnp(p):
    dt,k,rho,ar,b,f0,lj=unpack(p)
    if not (0.005<k<0.6 and -3<np.log10(rho)<2 and 0<=b<1+k and ar>1.5 and abs(dt)<0.02): return -np.inf
    if np.any(lj<-12) or np.any(lj>-4): return -np.inf
    inc=np.degrees(np.arccos(b/ar)); L=0 if prior=='none' else -0.5*((rho-RHO_MU)/RHO_SD)**2
    for g,j in zip(groups,lj):
        pm=g['pm']; pm.t0=dt; pm.rp=k; pm.a=ar; pm.inc=inc
        mo=g['M'].light_curve(pm)*f0; s2=g['e']**2+np.exp(2*j)
        L+=-0.5*np.sum((g['f']-mo)**2/s2+np.log(s2))
    return L
ng=len(groups)
best=None
for b0 in [0.2,0.6,0.9,1.0]:
    for lr in [-1.5,-0.8,0.0,0.7]:
        p0=np.r_[0,0.03,lr,b0,1.0,[-9]*ng]
        r=minimize(lambda p:-lnp(p),p0,method='Nelder-Mead',options=dict(maxiter=8000,maxfev=8000,xatol=1e-6,fatol=1e-4))
        if best is None or r.fun<best.fun: best=r
print('best start', best.x, -best.fun)
nd=len(best.x); nw=40
pos=best.x+1e-4*np.random.default_rng(1).standard_normal((nw,nd))
pos[:,3]=np.abs(pos[:,3])
S=emcee.EnsembleSampler(nw,nd,lnp); S.run_mcmc(pos,nsteps,progress=False)
ch=S.get_chain(discard=nsteps//3,flat=True,thin=5); lp=S.get_log_prob(discard=nsteps//3,flat=True,thin=5)
np.save(f'chain_{tag}.npy',ch)
dt,k,lrho,b=ch[:,0],ch[:,1],ch[:,2],ch[:,3]; rho=10**lrho
ar=(G*rho*(P0*86400)**2/(3*np.pi))**(1/3)
inc=np.arccos(b/ar)
T14=P0/np.pi*np.arcsin(np.sqrt(np.clip((1+k)**2-b**2,0,None))/(ar*np.sin(inc)))*24
def q(a): return [float(np.percentile(a,16)),float(np.median(a)),float(np.percentile(a,84))]
res=dict(src=src,prior=prior,groups=[(g['cad']*86400,g['npts']) for g in groups],t0_btjd=q(T00+dt),k=q(k),rho_star_cgs=q(rho),b=q(b),a_R=q(ar),T14_h=q(T14),
         grazing_frac=float(np.mean(b>1-k)),k_p99=float(np.percentile(k,99)),rho_p01=float(np.percentile(rho,1)),rho_p99=float(np.percentile(rho,99)),
         acc=float(np.mean(S.acceptance_fraction)),maxlnp=float(lp.max()),nsteps=nsteps,ld=U)
try: res['tau']=[float(v) for v in S.get_autocorr_time(quiet=True)]
except Exception as e: res['tau']=str(e)
print(json.dumps(res,indent=1)); json.dump(res,open(f'fit_{tag}.json','w'),indent=1)
