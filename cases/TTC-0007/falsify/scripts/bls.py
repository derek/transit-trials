import numpy as np, sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'scripts'); from common import *
from astropy.timeseries import BoxLeastSquares
mode=sys.argv[1]
z=np.load('lc_psf.npz'); t,a,q,s=z['t'],z['a'],z['q'],z['s']; m=(q==0)&~np.isin(s,[3,87]); t,a,s=t[m],a[m],s[m]
T=[];F=[];E=[]
for sec in np.unique(s):
    k=s==sec; ff=a[k]/np.median(a[k]); fd=detr(t[k],ff,np.zeros(k.sum(),bool),win=1.0); e=1.4826*np.nanmedian(np.abs(fd-1)); ok=np.isfinite(fd)&(np.abs(fd-1)<6*e)
    T.append(t[k][ok]);F.append(fd[ok]);E.append(np.full(ok.sum(),e))
t,f,e=map(np.concatenate,(T,F,E))
if 'removed' in mode: k=np.abs(phase(t))>1.5*D; t,f,e=t[k],f[k],e[k]
if 'flip' in mode: f=2-f
b=20/1440.; k=np.floor((t-t[0])/b).astype(np.int64); u,inv=np.unique(k,return_inverse=True); w=1/e**2
tb=np.bincount(inv,t*w)/np.bincount(inv,w); fb=np.bincount(inv,f*w)/np.bincount(inv,w); eb=1/np.sqrt(np.bincount(inv,w))
P=np.exp(np.arange(np.log(4),np.log(30),1.5e-5))
r=BoxLeastSquares(tb,fb,eb).power(P,[0.045,0.065],objective='snr'); j=np.argmax(r.depth_snr)
np.savez(f'bls_{mode}.npz',P=P[::1],snr=r.depth_snr.astype(np.float32))
print(mode,'N periods',len(P),'best P=%.5f depth=%.4f snr=%.1f ; 2nd-best far from it: %.1f'%(r.period[j],r.depth[j],r.depth_snr[j],np.max(r.depth_snr[np.abs(P/r.period[j]-1)>0.01])),flush=True)
