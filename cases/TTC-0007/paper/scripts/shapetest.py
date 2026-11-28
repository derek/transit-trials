# Shape test with free dilution, run on the real data and on injected false positives ("make it go red").
# For each fixed radius ratio k, optimise impact parameter, log density and a dilution factor d
# (observed dip = d x undiluted dip). Delta-chi2(k) relative to the best k tells which object sizes fit.
# Also a trapezoid test: flat-bottomed vs. V-shaped (no flat bottom) Delta-chi2.
import numpy as np, json, batman, warnings; warnings.filterwarnings('ignore')
from scipy.optimize import minimize
import tfit
F=json.load(open('../data/tfit_6000.json'))
base=np.array([F[n][0] for n in ['t0','P','k','b','log_rho','q1','q2','jit30','jit10','jit200']])
t,f0,grp=tfit.t,tfit.f.copy(),tfit.grp
sig2=tfit.e**2+base[7:][grp]**2
ph=(((t-base[0])/base[1]+0.5)%1-0.5)*base[1]; D=F['T14_h'][0]/24
best=tfit.model(base); resid=f0/best
def inj_model(k,b,lr):
    p=base.copy(); p[2]=k;p[3]=b;p[4]=lr; return tfit.model(p)
cases={'real data':f0,
       'V-shaped eclipse (triangle, 4.0% peak)':resid*(1-0.040*np.clip(1-np.abs(ph)/(D/2),0,None)),
       'blended EB: k=0.6 diluted to 2.9%':None}
m=inj_model(0.6,0.75,1.3); dil=0.029/(1-m.min()); cases['blended EB: k=0.6 diluted to 2.9%']=resid*(1-(1-m)*dil)
def chi2(f,p,d):
    mm=1-(1-tfit.model(p))*d; return np.sum((f-mm)**2/sig2)
def prof(f,k):
    def nl(x):
        b,lr,d=x; p=base.copy(); p[2]=k; p[3]=abs(b); p[4]=lr
        if abs(b)>=1+k or not(0<d<=1.0) or not(-1<lr<3): return 1e30
        return chi2(f,p,d)
    starts=[(b0,lr0,d0) for b0 in (0.1,0.5,0.9,1.0+0.6*k) for lr0 in (1.0,1.7) for d0 in (min(1,(0.029/k**2)),)]
    starts=[s for s in starts if s[0]<1+k]
    return min((minimize(nl,s,method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=3000)) for s in starts),key=lambda r:r.fun)
def trap(f):
    # trapezoid: depth, total duration, flat fraction; V = flat fraction 0
    x=np.abs(ph)
    def mod(dep,T,fr):
        Tf=T*fr; y=np.where(x<Tf/2,dep,np.where(x<T/2,dep*(T/2-x)/max(T/2-Tf/2,1e-6),0)); return 1-y
    nl=lambda q:np.sum((f-mod(q[0],q[1],np.clip(q[2],0,0.999)))**2/sig2)
    r1=min((minimize(nl,[0.03,D,fr],method='Nelder-Mead') for fr in (0.3,0.6,0.8)),key=lambda r:r.fun)
    r0=minimize(lambda q:nl([q[0],q[1],0.0]),[0.04,D*1.2],method='Nelder-Mead')
    return float(r0.fun-r1.fun), float(np.clip(r1.x[2],0,1))
out={}
for name,f in cases.items():
    ks=[0.17,0.3,0.4,0.5,0.6,0.8]; c=[prof(f,k).fun for k in ks]; c=np.array(c)-min(c)
    dv,fr=trap(f)
    out[name]=dict(k=ks,dchi2=c.tolist(),V_minus_flat_dchi2=dv,flat_fraction=fr)
    print(name,'| dchi2(k):',' '.join('%.2f:%.1f'%(k,x) for k,x in zip(ks,c)),'| V-shape dchi2 %+.1f, flat fraction %.2f'%(dv,fr),flush=True)
json.dump(out,open('../data/shapetest.json','w'),indent=1)
