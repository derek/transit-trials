import numpy as np, sys, json, batman, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'scripts'); from common import *
from scipy.optimize import minimize
t0b,Pb=np.load('fitA.npy')[:2]
def run(t,y,ye,cad,u,lab):
    pm=batman.TransitParams(); pm.per=Pb; pm.t0=t0b; pm.rp=0.15; pm.a=60; pm.inc=89.5; pm.ecc=0; pm.w=90; pm.u=u; pm.limb_dark='quadratic'
    Ms=[(cad==c,batman.TransitModel(pm,t[cad==c],supersample_factor=max(int(round(c*86400/100)),1),exp_time=c)) for c in np.unique(cad)]
    def model(rp,ar,b,dil=1.0):
        pm.rp=rp; pm.a=ar; pm.inc=np.degrees(np.arccos(min(b/ar,1))); out=np.zeros(len(t))
        for msk,M in Ms: out[msk]=M.light_curve(pm)-1
        return dil*out
    w=1/ye**2
    def chi(mo): off=np.sum((y-mo)*w)/w.sum(); return np.sum(((y-mo-off)/ye)**2)
    fA=lambda p: chi(model(p[0],p[1],p[2])) if (0<p[0]<0.5 and 0<=p[2]<1 and p[1]>5) else 1e12
    rA=min([minimize(fA,[0.16,a0,b0],method='Nelder-Mead') for a0 in (50,70) for b0 in (0.1,0.5)],key=lambda r:r.fun); sc=rA.fun/(len(t)-4)
    s=f'{lab}: planet fit k={rA.x[0]:.3f} a/R={rA.x[1]:.0f} b={rA.x[2]:.2f} |'
    for k in [0.3,0.5,1.0]:
        fk=lambda p: chi(model(k,p[0],p[1],p[2])) if (p[0]>3 and 0<=p[1]<1+k and 0<p[2]<=1) else 1e12
        r=min([minimize(fk,[a0,b0,d0],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=3000)) for a0 in (45,70) for b0 in (0.0,0.9*(1+k)) for d0 in (0.03/k**2,0.5)],key=lambda r:r.fun)
        s+=' k=%.1f: %+.1f'%(k,(r.fun-rA.fun)/sc)
    print(s,flush=True)
z=np.load('lc_psf_det.npz'); info=json.load(open('psfinfo.json'))
t,f,s,e=z['t'],z['f'],z['s'],z['e']; tf=np.array([info[str(k)]['tf'] for k in s]); m=np.abs(phase(t))<4*D
cad=np.where(s<=13,1800,np.where(s<=39,600,200))/86400.
print('rescaled delta-chi2 of bigger-object models relative to planet fit (9 = 3 sigma, 25 = 5 sigma)')
for u in ([0.25,0.40],[0.10,0.30],[0.50,0.30],[0.0,0.0]):
    run(t[m],((f-1)*tf/100)[m],(e*tf/100)[m],cad[m],u,f'PSF photometry, limb darkening {u}')
run(t[m],(f-1)[m],e[m],cad[m],[0.25,0.40],'PSF photometry, fractional units (no flux weighting)')
# prior thread's independent simple-aperture detrended light curve
p=np.load('/mnt/project-files/discovery-tess-planets/data/tesscut_38699429.npz'); t2,f2,s2=p['t'],p['f'],p['s']
e2=np.array([1.4826*np.median(np.abs(f2[s2==k]-1)) for k in np.unique(s2)])[np.searchsorted(np.unique(s2),s2)]
m2=(np.abs(phase(t2))<4*D)&(np.abs(f2-1)<6*e2); cad2=np.where(s2<=13,1800,np.where(s2<=39,600,200))/86400.
run(t2[m2],(f2-1)[m2],e2[m2],cad2[m2],[0.25,0.40],'earlier thread aperture photometry')
