import numpy as np, sys, json, batman
sys.path.insert(0,'scripts'); from common import *
from scipy.optimize import minimize, differential_evolution
z=np.load('lc_psf_det.npz'); info=json.load(open('psfinfo.json'))
t,f,s,e=z['t'],z['f'],z['s'],z['e']
tf=np.array([info[str(k)]['tf'] for k in s]); A0=100.0
y=(f-1)*tf/A0; ye=e*tf/A0            # dip in units of a nominal 100 e/s star
x=phase(t); m=np.abs(x)<4*D; t,y,ye,s=t[m],y[m],ye[m],s[m]
cad=np.where(s<=13,1800,np.where(s<=39,600,200))/86400.
pm=batman.TransitParams(); pm.per=P0; pm.t0=T0; pm.rp=0.15; pm.a=60; pm.inc=89.5; pm.ecc=0; pm.w=90; pm.u=[0.25,0.40]; pm.limb_dark='quadratic'
Ms=[(cad==c,batman.TransitModel(pm,t[cad==c],supersample_factor=int(round(c*86400/100)),exp_time=c)) for c in np.unique(cad)]
def model(t0,P,rp,ar,b,dil=1.0):
    pm.t0=t0; pm.per=P; pm.rp=rp; pm.a=ar; pm.inc=np.degrees(np.arccos(min(b/ar,1))); out=np.zeros(len(t))
    for msk,M in Ms: out[msk]=M.light_curve(pm)-1
    return dil*out
def chi(mo): 
    # free vertical offset absorbed analytically
    w=1/ye**2; off=np.sum((y-mo)*w)/w.sum(); return np.sum(((y-mo-off)/ye)**2)
c_null=chi(np.zeros(len(t))); print('N points',len(t),'chi2 flat',round(c_null,1))
# A: planet
fA=lambda p: chi(model(p[0],p[1],p[2],p[3],p[4])) if (0<p[2]<0.5 and 0<=p[4]<1 and p[3]>5) else 1e12
rA=minimize(fA,[T0,P0,0.16,65,0.4],method='Nelder-Mead',options=dict(maxiter=6000,xatol=1e-7,fatol=1e-4))
print('A planet-like  chi2 %.1f  t0 %.4f P %.6f rp %.3f a/R %.1f b %.2f'%(rA.fun,*rA.x))
t0b,Pb=rA.x[:2]
rho=lambda ar,P: 3*np.pi*ar**3/(6.674e-8*(P*86400)**2)
print('   implied stellar density %.1f g/cc ; depth(model, 100 e/s units) %.4f'%(rho(rA.x[3],Pb),-model(*rA.x).min()))
# profile over b (0..1.6) with rp free up to 2 -> grazing family
print('profile: b, best rp, a/R, chi2-chi2A, density')
prof=[]
for b in [0,0.3,0.5,0.7,0.8,0.9,0.95,1.0,1.05,1.1,1.2,1.4,1.7]:
    best=None
    for rp0 in ([0.15,0.2] if b<0.9 else [max(b-0.9,0.12),b-0.75,b-0.5,b,1.0]):
        fb=lambda p: chi(model(t0b,Pb,p[0],p[1],b)) if (0.01<p[0]<3 and p[1]>3 and b<1+p[0]) else 1e12
        r=minimize(fb,[rp0,60],method='Nelder-Mead',options=dict(xatol=1e-5,fatol=1e-4))
        if best is None or r.fun<best.fun: best=r
    prof.append((b,best.x[0],best.x[1],best.fun-rA.fun,rho(best.x[1],Pb))); print('  b=%.2f rp=%.3f a/R=%.1f dchi2=%+.1f rho=%.1f'%prof[-1])
# C: diluted equal twins (rp=1, period may be P or 2P: geometry same), dilution free
print('C: diluted twin EB (rp=1): b, a/R(sum radii units R1), dilution, dchi2 ; twin M-dwarf physical a/R1 at P: see text')
for b in [0.0,0.5,1.0,1.3,1.5,1.7,1.8,1.9]:
    fc=lambda p: chi(model(t0b,Pb,1.0,p[0],b,p[1])) if (p[0]>3 and 0<p[1]<=1.0) else 1e12
    best=None
    for a0 in [30,60,120]:
        for d0 in [0.05,0.3,0.9]:
            r=minimize(fc,[a0,d0],method='Nelder-Mead',options=dict(xatol=1e-5,fatol=1e-4))
            if best is None or r.fun<best.fun: best=r
    print('  b=%.2f a/R=%.1f dil=%.3f dchi2=%+.1f'%(b,best.x[0],best.x[1],best.fun-rA.fun))
# binned folded curve for figure
xx=phase(t,Pb,t0b)*24; bins=np.linspace(-4,4,49); idx=np.digitize(xx,bins); B=[]
w=1/ye**2; off=np.sum((y-model(*rA.x))*w)/w.sum()
for i in range(1,len(bins)):
    k=idx==i
    if k.sum()>3: B.append((0.5*(bins[i]+bins[i-1]),np.sum((y[k]-off)*w[k])/w[k].sum(),1/np.sqrt(w[k].sum())))
np.save('fold_binned.npy',np.array(B)); np.save('fitA.npy',rA.x)
