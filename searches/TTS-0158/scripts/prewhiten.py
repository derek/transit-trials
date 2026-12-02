import json, numpy as np
from astropy.timeseries import LombScargle
from transit import data, single
TIC=401789773
def prewhiten(L, nmax=15, snr_stop=4.0):
    """Per sector: subtract sinusoids one at a time (refit all jointly each step) until the next peak's amplitude
    is below snr_stop x the residual noise in the periodogram's neighbourhood. Same code for real and flipped data."""
    L={k:np.array(v,copy=True) for k,v in L.items()}; info={}
    g=(L['q']==0)&np.isfinite(L['f'])
    for s in np.unique(L['s'][g]):
        m=g&(L['s']==s); t=L['t'][m]; f=L['f'][m]/np.median(L['f'][m]); freqs=[]
        r=f-1; use=np.ones(len(t),bool)
        for it in range(4):
          freqs=[]; r=np.where(use,f-1,0.0)
          for _ in range(nmax):
            tt,rr=t[use],r[use]
            fr,p=LombScargle(tt,rr).autopower(minimum_frequency=0.1,maximum_frequency=6,samples_per_peak=10)
            nu=fr[np.argmax(p)]
            A=np.sqrt(np.sum(LombScargle(tt,rr).model_parameters(nu)[1:]**2))
            noise=np.median(np.sqrt(4*np.var(rr)/len(rr)))*np.sqrt(np.pi/4)*2   # approx mean amplitude spectrum level
            if A<snr_stop*noise: break
            freqs.append(nu)
            X=np.column_stack([np.ones_like(t)]+[fn(2*np.pi*q*t) for q in freqs for fn in (np.sin,np.cos)])
            c,*_=np.linalg.lstsq(X[use],f[use]-1,rcond=None); r=(f-1)-X@c
          X=np.column_stack([np.ones_like(t)]+[fn(2*np.pi*q*t) for q in freqs for fn in (np.sin,np.cos)])
          c,*_=np.linalg.lstsq(X[use],f[use]-1,rcond=None); r=(f-1)-X@c
          # mask any 3-hour stretch that sits low (a dip must not be fitted away), then refit; the flipped copy
          # goes through this same function, so its 'dips' (real brightenings) are masked the same way
          o=np.argsort(t); sm=np.convolve(r[o],np.ones(9)/9,'same'); smo=np.empty_like(sm); smo[o]=sm
          mad=1.4826*np.median(np.abs(smo-np.median(smo)))
          low=smo<-3*mad
          new=np.ones(len(t),bool)
          for i in np.where(low)[0]: new[np.abs(t-t[i])<0.3]=False
          if (new==use).all(): break
          use=new
        model=1+X@c
        L['f'][m]=f/model
        info[int(s)]=[round(float(x),4) for x in freqs]
    L['f'][~g]=np.nan
    return L, info
if __name__=='__main__':
    L=data.load(TIC,'tess-spoc')
    P,info=prewhiten(L); print('frequencies removed per sector (c/d):',info)
    for s,tb,fb,c in single.binlc(P):
        D=single.box(1-single.detrend(tb,fb),22); gd=np.isfinite(D)
        print(s,'11h box scatter ppm',round(1.4826*np.median(np.abs(D[gd]-np.median(D[gd])))*1e6))
    flipped=dict(P); 
    ev=single.search(P,thr=5.0); nu=single.search(P,sign=-1,thr=5.0)
    print('real:',[(round(e[0],2),e[1],round(e[2]*1e6),round(e[3],1),e[4]) for e in ev[:10]])
    print('flip:',[(round(e[0],2),e[1],round(e[2]*1e6),round(e[3],1),e[4]) for e in nu[:10]])
    json.dump(dict(freqs=info,real=ev,null=nu),open('hunt_prewhitened.json','w'),default=float)
