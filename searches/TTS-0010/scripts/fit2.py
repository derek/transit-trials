# Free-density transit fit (no stellar prior), batman + emcee, exposure-integrated per cadence group, one jitter
# per group, quadratic LD fixed (Claret 2017 TESS). Phase computed either on the linear ephemeris or, with
# recentre=<evfit json>, on each event's own measured mid-time (as the authors did for the 36 d signal).
# usage: fit2.py <key> <src[:sectors,..]>[+src2...] [recentre_json|none] [nsteps] [tag]
import sys,json,os; sys.path.insert(0,'.')
import numpy as np, batman, emcee
from scipy.optimize import minimize
from cfg import STARS
key=sys.argv[1]; spec=sys.argv[2]; rec=sys.argv[3] if len(sys.argv)>3 else 'none'
nsteps=int(sys.argv[4]) if len(sys.argv)>4 else 5000; tag=sys.argv[5] if len(sys.argv)>5 else 'main'
S=STARS[key]; P,T0,D=S['P'],S['T0'],S['dur']; U=[0.39,0.21] if S['tic']==402710280 else [0.48,0.18]
T,F,C=[],[],[]
for part in spec.split('+'):
    src,_,ss=part.partition(':'); z=np.load(os.path.expanduser(f"~/work/data/lc_{S['tic']}_{src}.npz"))
    m=np.ones(len(z['t']),bool) if not ss else np.isin(z['sector'],[int(x) for x in ss.split(',')])
    t,f,c=z['t'][m],z['f'][m],z['cad'][m]
    for k2,s2 in STARS.items():   # mask other signals of the star
        if k2!=key and s2['tic']==S['tic'] and s2['T0'] is not None and abs(s2['P']-P)>0.01:
            x2=(((t-s2['T0'])/s2['P']+0.5)%1-0.5)*s2['P']; mm=np.abs(x2)>0.6*s2['dur']+0.01; t,f,c=t[mm],f[mm],c[mm]
    if rec!='none':
        ev=json.load(open(rec)); x=np.full(len(t),9.0)
        for e in ev:
            w=np.abs(t-e['tc_btjd'])<0.8; x[w]=t[w]-e['tc_btjd']
    else: x=(((t-T0)/P+0.5)%1-0.5)*P
    w=np.abs(x)<max(3*D,0.25); T.append(x[w]); F.append(f[w]); C.append(c[w])
x=np.concatenate(T); f=np.concatenate(F); c=np.concatenate(C)
groups=[]
for cad in sorted(set(np.round(c*86400/10)*10)):
    m=np.abs(c*86400-cad)<15
    if m.sum()<50: continue
    bw=2/1440 if cad<700 else cad/86400; b=np.round(x[m]/bw).astype(int); _,iv=np.unique(b,return_inverse=True)
    n=np.bincount(iv); xb=np.bincount(iv,x[m])/n; fb=np.bincount(iv,f[m])/n
    sd=np.std(f[m][np.abs(x[m])>0.8*D]); eb=sd/np.sqrt(n)
    pm=batman.TransitParams(); pm.t0=0; pm.per=P; pm.rp=0.03; pm.a=20; pm.inc=89; pm.ecc=0; pm.w=90; pm.u=U; pm.limb_dark='quadratic'
    M=batman.TransitModel(pm,xb,supersample_factor=max(int(round(cad/60)),1),exp_time=cad/86400)
    groups.append(dict(cad=cad,x=xb,f=fb,e=eb,M=M,pm=pm,npts=int(m.sum())))
    print('group %.0fs: %d pts -> %d bins, sd %.0f ppm'%(cad,m.sum(),len(xb),sd*1e6))
G=6.674e-8
def unpack(p):
    dt,k,lrho,b,f0=p[:5]; rho=10**lrho; ar=(G*rho*(P*86400)**2/(3*np.pi))**(1/3); return dt,k,rho,ar,b,f0,p[5:]
def lnp(p):
    dt,k,rho,ar,b,f0,lj=unpack(p)
    if not (0.003<k<0.6 and -3<np.log10(rho)<2.5 and 0<=b<1+k and ar>1.5 and abs(dt)<0.03): return -np.inf
    if np.any(lj<-14) or np.any(lj>-4): return -np.inf
    inc=np.degrees(np.arccos(b/ar)); L=0.0
    for g,j in zip(groups,lj):
        pm=g['pm']; pm.t0=dt; pm.rp=k; pm.a=ar; pm.inc=inc
        mo=g['M'].light_curve(pm)*f0; s2=g['e']**2+np.exp(2*j); L+=-0.5*np.sum((g['f']-mo)**2/s2+np.log(s2))
    return L
ng=len(groups); best=None
for b0 in [0.1,0.5,0.85,1.0]:
    for lr in [-1.0,-0.3,0.3,0.7]:
        r=minimize(lambda p:-lnp(p),np.r_[0,S['k'],lr,b0,1.0,[-10]*ng],method='Nelder-Mead',options=dict(maxiter=10000,maxfev=10000,xatol=1e-7,fatol=1e-5))
        if best is None or r.fun<best.fun: best=r
nd=len(best.x); nw=max(32,2*nd+4); rg=np.random.default_rng(1)
pos=best.x+np.r_[1e-4,1e-4,1e-2,1e-2,1e-5,[1e-2]*ng]*rg.standard_normal((nw,nd)); pos[:,3]=np.abs(pos[:,3])
Sm=emcee.EnsembleSampler(nw,nd,lnp); Sm.run_mcmc(pos,nsteps,progress=False)
ch=Sm.get_chain(discard=nsteps//3,flat=True,thin=5)
dt,k,lrho,b=ch[:,0],ch[:,1],ch[:,2],ch[:,3]; rho=10**lrho; ar=(G*rho*(P*86400)**2/(3*np.pi))**(1/3); inc=np.arccos(b/ar)
T14=P/np.pi*np.arcsin(np.sqrt(np.clip((1+k)**2-b**2,0,None))/(ar*np.sin(inc)))*24
def q(a): return [float(np.percentile(a,16)),float(np.median(a)),float(np.percentile(a,84))]
st=json.load(open(os.path.expanduser('~/work/out/star.json')))[str(S['tic'])]
R=np.random.default_rng(2).normal(st['R_sun'][1],(st['R_sun'][2]-st['R_sun'][0])/2,len(k))
res=dict(key=key,spec=spec,recentre=rec,groups=[(g['cad'],g['npts']) for g in groups],k=q(k),rho_star_sun=q(rho/1.41),b=q(b),a_R=q(ar),T14_h=q(T14),
         depth_ppm_approx=q(k**2*1e6),Rp_earth=q(k*R*109.08),grazing_frac=float(np.mean(b>1-k)),b_p95=float(np.percentile(b,95)),
         rho_star_measured_sun=st['rho_sun'],acc=float(np.mean(Sm.acceptance_fraction)),nsteps=nsteps,ld=U)
rs=(st['rho_sun'][2]-st['rho_sun'][0])/2; rf=(res['rho_star_sun'][2]-res['rho_star_sun'][0])/2
res['density_tension_sigma']=float((res['rho_star_sun'][1]-st['rho_sun'][1])/np.hypot(rs,rf))
try: res['tau_max']=float(np.max(Sm.get_autocorr_time(quiet=True)))
except Exception as e: res['tau_max']=str(e)
print(json.dumps(res,indent=0)); json.dump(res,open(os.path.expanduser(f'~/work/out/fit_{key}_{tag}.json'),'w'),indent=1)
np.save(os.path.expanduser(f'~/work/out/chain_{key}_{tag}.npy'),ch)
