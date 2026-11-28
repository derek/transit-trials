import sys; sys.path.insert(0,'..')
import numpy as np, batman, srch3, emcee, json
from scipy.optimize import minimize
tic,P0,t00=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); u=[float(x) for x in sys.argv[4:6]]
z=np.load(f'../lcs/{tic}.npz'); t=z['t']; f=z['f'].astype(float); o=np.argsort(t); t,f=t[o],f[o]
# detrend native cadence with transits masked
from oos import detr
D=float(sys.argv[6]); fd=detr(t,f,P0,t00,D); g=np.isfinite(fd); t,fd=t[g],fd[g]
x=(((t-t00)/P0+0.5)%1-0.5)*P0; w=np.abs(x)<5*D; t,fd=t[w],fd[w]
sd=1.4826*np.median(np.abs(fd-np.median(fd))); m=np.abs(fd-1)<6*sd; t,fd=t[m],fd[m]
# exposure: mix of 30min/10min/200s cadences -> supersample per point
cad=np.r_[np.diff(t),0.0]; cad=np.clip(np.where(cad>0.03,0.0208,cad),0.0023,0.0208)
groups=[(c,np.abs(cad-c)<1e-3) for c in [0.0208,0.00694,0.00231]]
pm=batman.TransitParams(); pm.per=P0; pm.t0=t00; pm.rp=0.15; pm.a=60; pm.inc=89.5; pm.ecc=0; pm.w=90; pm.u=u; pm.limb_dark='quadratic'
Ms=[]
for c,msk in groups:
    if msk.sum(): Ms.append((msk,batman.TransitModel(pm,t[msk],supersample_factor=max(int(c/0.0014),1),exp_time=c)))
def model(p):
    t0,P,rp,ar,b=p; pm.t0=t0; pm.per=P; pm.rp=rp; pm.a=ar
    if b>=1+rp or b<0 or ar<2: return None
    pm.inc=np.degrees(np.arccos(b/ar)); out=np.ones(len(t))
    for msk,M in Ms: out[msk]=M.light_curve(pm)
    return out
def lnp(p):
    mo=model(p)
    if mo is None or p[2]<=0: return -np.inf
    return -0.5*np.sum((fd-mo)**2)/sd**2
p0=np.array([t00,P0,float(sys.argv[7]),float(sys.argv[8]),0.3])
r=minimize(lambda p:-lnp(p),p0,method='Nelder-Mead',options=dict(maxiter=4000,xatol=1e-7,fatol=1e-3))
nw=24; pos=r.x+1e-5*np.random.randn(nw,5)*np.array([1,0.01,10,1000,1000])
pos[:,4]=np.abs(pos[:,4])
S=emcee.EnsembleSampler(nw,5,lnp); S.run_mcmc(pos,3000,progress=False)
ch=S.get_chain(discard=1000,flat=True)
names=['t0','P','rp','a_R','b']
res={n:(float(np.median(ch[:,i])),float(np.std(ch[:,i]))) for i,n in enumerate(names)}
ar=ch[:,3]; rho=3*np.pi*ar**3/(6.674e-8*(ch[:,1]*86400)**2)
res['rho_star_cgs']=(float(np.median(rho)),float(np.percentile(rho,16)),float(np.percentile(rho,84)))
res['depth_rp2']=float(np.median(ch[:,2]**2)); res['sd']=float(sd); res['n']=len(t)
print(json.dumps(res,indent=1)); json.dump(res,open(f'fit_{tic}.json','w'))
