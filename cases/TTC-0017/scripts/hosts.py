# Profile likelihood over the host star's density, and the companion-host test.
# Same data/model as fit.py (QLP, phase-binned per cadence group, exposure-integrated batman, jitter per group).
# (1) For a grid of fixed stellar densities, maximise over t0, k, b, baseline, jitters -> which densities the
#     transit SHAPE allows (dchi2 relative to the best).
# (2) Companion host: an unresolved bound dwarf companion of mass Mc (Pecaut & Mamajek-like relations, same
#     distance) with its density and its share of the light (dilution); dchi2 vs the target-host fit.
# usage: hosts.py <src>  -> hosts_<src>.json
import numpy as np, batman, json, sys
from scipy.optimize import minimize
src=sys.argv[1] if len(sys.argv)>1 else 'qlp'
P0=2.6812207710; T00=2460931.895775-2457000; U=[0.24,0.30]; G=6.674e-8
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
    groups.append(dict(x=xb,f=fb,e=eb,M=M,pm=pm))
ng=len(groups)
def nll(p,rho,dil):
    dt,k,b,f0=p[:4]; lj=p[4:]
    ar=(G*rho*(P0*86400)**2/(3*np.pi))**(1/3)
    if not (0.003<k<0.95 and 0<=b<1+k and abs(dt)<0.02 and ar>1.2) or np.any(lj<-12) or np.any(lj>-4): return 1e30
    inc=np.degrees(np.arccos(min(b/ar,1))); L=0
    for g,j in zip(groups,lj):
        pm=g['pm']; pm.t0=dt; pm.rp=k; pm.a=ar; pm.inc=inc
        mo=(1-(1-g['M'].light_curve(pm))*dil)*f0; s2=g['e']**2+np.exp(2*j)
        L+=0.5*np.sum((g['f']-mo)**2/s2+np.log(s2))
    return L
def best(rho,dil=1.0):
    rs=[]
    for k0 in [0.025/np.sqrt(dil),0.05/np.sqrt(dil),0.15/np.sqrt(dil),0.4]:
        for b0 in [0.3,0.8,0.95,1.05,1.2]:
            if k0>0.94 or b0>=1+k0: continue
            r=minimize(nll,np.r_[0.0,k0,b0,1.0,[-9]*ng],args=(rho,dil),method='Nelder-Mead',options=dict(maxiter=6000,maxfev=6000,xatol=1e-6,fatol=1e-4))
            rs.append(r)
    r=min(rs,key=lambda r:r.fun); return float(r.fun),r.x
out=dict(src=src,profile=[],companions=[])
for lr in np.arange(-1.6,1.61,0.2):
    v,xx=best(10**lr); out['profile'].append(dict(log_rho=float(lr),nll=v,k=float(xx[1]),b=float(xx[2])))
    print('log rho %.1f  nll %.2f  k %.3f b %.3f'%(lr,v,xx[1],xx[2]),flush=True)
mn=min(p['nll'] for p in out['profile'])
for p in out['profile']: p['dchi2']=2*(p['nll']-mn)
# target host: own measured density 0.186 g/cc
ref,xr=best(0.186); out['target']=dict(rho=0.186,nll=ref,k=float(xr[1]),b=float(xr[2]),dchi2_vs_profile_min=2*(ref-mn))
print('target rho 0.186: k %.3f b %.3f dchi2 vs best density %.1f'%(xr[1],xr[2],2*(ref-mn)))
# bound main-sequence companions (approximate dwarf sequence: M, R, M_G; TESS-band flux ratio from G with
# a colour term: cooler stars are relatively brighter in TESS than in G)
seq=[(1.2,1.20,3.6,0.55),(1.0,1.00,4.7,0.75),(0.9,0.90,5.3,0.85),(0.8,0.78,5.9,1.0),(0.7,0.68,6.6,1.2),(0.6,0.58,7.5,1.6),(0.5,0.48,8.6,2.0),(0.4,0.39,9.6,2.4),(0.3,0.30,10.6,2.7),(0.2,0.21,11.9,3.0),(0.1,0.12,14.5,3.6)]
MGp=2.31; BRp=0.53   # target M_G (star.json) and approx intrinsic BP-RP
for Mc,Rc,MG,BR in seq:
    dG=MG-MGp; dT=dG-0.45*(BR-BRp)       # rough: T-G ~ -0.45 (BP-RP)
    fr=10**(-0.4*dT); dil=fr/(1+fr); rho=1.41*Mc/Rc**3
    v,xx=best(rho,dil)
    out['companions'].append(dict(Mc=Mc,Rc=Rc,rho=rho,flux_ratio=fr,dil=dil,k=float(xx[1]),b=float(xx[2]),R_body_Rearth=float(xx[1]*Rc*109.1),dchi2=2*(v-ref)))
    print('Mc %.1f rho %.2f F_c/F_t %.4f k %.3f b %.2f R_body %.1f Re  dchi2 vs target %+.1f'%(Mc,rho,fr,xx[1],xx[2],xx[1]*Rc*109.1,2*(v-ref)),flush=True)
json.dump(out,open(f'hosts_{src}.json','w'),indent=1)
