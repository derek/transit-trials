import numpy as np, sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'scripts'); from common import *
import lc2
from astropy.timeseries import BoxLeastSquares
z=np.load('lc_psf.npz'); info=json.load(open('psfinfo.json'))
def binlc(t,f,b=15/1440.):
    k=np.floor((t-t[0])/b).astype(np.int64); u,inv,c=np.unique(k,return_inverse=True,return_counts=True); return np.bincount(inv,t)/c,np.bincount(inv,f)/c
def bls(t,f,lab):
    tb,fb=binlc(t,f); P=np.exp(np.linspace(np.log(3),np.log(30),12000))
    r=BoxLeastSquares(tb,fb).power(P,[0.04,0.06,0.08],objective='snr'); j=np.argmax(r.power)
    sde=(r.power[j]-np.median(r.power))/(1.4826*np.median(np.abs(r.power-np.median(r.power))))
    print('%-34s best P=%.4f d  depth=%.4f  snr=%.1f  SDE=%.1f'%(lab,r.period[j],r.depth[j],r.depth_snr[j],sde)); return r
# ephemeris-blind detrend (no transit mask): 1-day median filter
t,a,q,s=z['t'],z['a'],z['q'],z['s']; m=(q==0)&~np.isin(s,[3,87]); t,a,s=t[m],a[m],s[m]
T=[];F=[]
for sec in np.unique(s):
    k=s==sec; ff=a[k]/np.median(a[k]); fd=detr(t[k],ff,np.zeros(k.sum(),bool),win=1.0); e=1.4826*np.nanmedian(np.abs(fd-1)); ok=np.isfinite(fd)&(np.abs(fd-1)<6*e)
    T.append(t[k][ok]);F.append(fd[ok])
t,f=np.concatenate(T),np.concatenate(F)
bls(t,f,'real data (blind detrend)')
real=np.abs(phase(t))<1.5*D
bls(t[~real],f[~real],'real transits removed')
bls(t,2-f,'flipped upside down')
bls(t[~real],2-f[~real],'flipped, transits removed')
# injection-recovery: inject box of same absolute depth at other periods into raw flux, recover with ephemeris-masked pipeline
rng=np.random.default_rng(7); rec=[]
A=z['a'].copy(); tt=z['t']; ss=z['s']; tfv=np.array([info.get(str(k),{'tf':np.nan})['tf'] for k in ss])
for i in range(40):
    P=rng.uniform(8,16); t0=T0+rng.uniform(0.1,0.9)*P; inj=A.copy(); intr=np.abs(phase(tt,P,t0))<0.5*D*0.85
    inj[intr]-=0.0298*tfv[intr]
    t2,f2,s2,e2=lc2.build(P=P,t0=t0,arr=inj); realm=np.abs(phase(t2))<1.5*D; t2,f2,e2=t2[~realm],f2[~realm],e2[~realm]
    x=phase(t2,P,t0); ine=np.abs(x)<0.35*D; oot=(np.abs(x)>D)&(np.abs(x)<5*D); w=1/e2**2
    rec.append(np.average(f2[oot],weights=w[oot])-np.average(f2[ine],weights=w[ine]))
rec=np.array(rec); print('injected depth 0.0298 at 40 random ephemerides: recovered %.4f +- %.4f (scatter), min %.4f max %.4f'%(rec.mean(),rec.std(),rec.min(),rec.max()))
np.save('inject.npy',rec)
