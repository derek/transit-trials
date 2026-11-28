import numpy as np, sys, json, batman, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'scripts'); from common import *
from scipy.optimize import minimize
z=np.load('lc_psf_det.npz'); info=json.load(open('psfinfo.json'))
t,f,s,e=z['t'],z['f'],z['s'],z['e']; tf=np.array([info[str(k)]['tf'] for k in s])
y=(f-1)*tf/100; ye=e*tf/100; x=phase(t); m=np.abs(x)<4*D; T,Y,YE,S=t[m],y[m],ye[m],s[m]
t0b,Pb=np.load('fitA.npy')[:2]
def run(sel,lab):
    t,y,ye,s=T[sel],Y[sel],YE[sel],S[sel]
    cad=np.where(s<=13,1800,np.where(s<=39,600,200))/86400.
    pm=batman.TransitParams(); pm.per=Pb; pm.t0=t0b; pm.rp=0.15; pm.a=60; pm.inc=89.5; pm.ecc=0; pm.w=90; pm.u=[0.25,0.40]; pm.limb_dark='quadratic'
    Ms=[(cad==c,batman.TransitModel(pm,t[cad==c],supersample_factor=int(round(c*86400/100)),exp_time=c)) for c in np.unique(cad)]
    def model(rp,ar,b,dil=1.0):
        pm.rp=rp; pm.a=ar; pm.inc=np.degrees(np.arccos(min(b/ar,1))); out=np.zeros(len(t))
        for msk,M in Ms: out[msk]=M.light_curve(pm)-1
        return dil*out
    w=1/ye**2
    def chi(mo): off=np.sum((y-mo)*w)/w.sum(); return np.sum(((y-mo-off)/ye)**2)
    c0=chi(np.zeros(len(t)))
    fA=lambda p: chi(model(p[0],p[1],p[2])) if (0<p[0]<0.5 and 0<=p[2]<1 and p[1]>5) else 1e12
    rA=min([minimize(fA,[0.16,a0,b0],method='Nelder-Mead') for a0 in (50,70) for b0 in (0.1,0.5)],key=lambda r:r.fun)
    scale=rA.fun/(len(t)-4)
    print(f'{lab}: n={len(t)} planet fit rp={rA.x[0]:.3f} a/R={rA.x[1]:.1f} b={rA.x[2]:.2f} chi2={rA.fun:.0f} (red.chi2 {scale:.2f}); detection dchi2={c0-rA.fun:.0f}')
    out=[]
    for k in [0.2,0.25,0.3,0.4,0.5,0.7,1.0]:
        fk=lambda p: chi(model(k,p[0],p[1],p[2])) if (p[0]>3 and 0<=p[1]<1+k and 0<p[2]<=1) else 1e12
        r=min([minimize(fk,[a0,b0,d0],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=3000)) for a0 in (45,70) for b0 in (0.0,0.6,0.9*(1+k)) for d0 in (0.03/k**2 if k>0.2 else 0.7,0.5)],key=lambda r:r.fun)
        out.append((k,r.x[0],r.x[1],r.x[2],(r.fun-rA.fun),(r.fun-rA.fun)/scale))
        print('   size ratio k=%.2f: a/R=%.1f b=%.2f light-fraction=%.3f  dchi2=%+.1f (rescaled %+.1f)'%out[-1])
    return out
o=run(np.ones(len(T),bool),'ALL'); json.dump(o,open('shape_kprofile.json','w'))
run(S>=61,'200-s cadence only'); run(S<=39,'30+10 min only')
ep=np.round((T-t0b)/Pb).astype(int); run(ep%2==0,'even transits'); run(ep%2==1,'odd transits')
