import sys, numpy as np, json
from astropy.timeseries import LombScargle
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
P=11.718161; T0=2458329.5278-2457000
d=lc.lightcurve(38699429,'tess-spoc'); g=d.good()
t=np.asarray(g['time'],float); s=np.asarray(g['sector'])
ph=((t-T0)/P+0.5)%1-0.5
intr=np.abs(ph*P*24)<1.5
res={}
freq=1/np.linspace(0.5,14,4000)[::-1]
freq=np.linspace(1/14,1/0.5,6000)
for col in ['pdcsap_flux','sap_flux']:
  f=np.asarray(g[col],float)
  out=[]
  for sec in np.unique(s):
    m=(s==sec)&~intr&np.isfinite(f)
    tt=t[m]; ff=f[m]/np.nanmedian(f[m])-1
    # bin to 30 min
    b=np.floor((tt-tt.min())/(1/48)).astype(int)
    tb=np.bincount(b,tt)/np.maximum(np.bincount(b),1); fb=np.bincount(b,ff)/np.maximum(np.bincount(b),1); n=np.bincount(b)
    k=n>0; tb,fb=tb[k],fb[k]
    # sigma clip flares
    med=np.median(fb); mad=1.4826*np.median(np.abs(fb-med)); k=np.abs(fb-med)<5*mad; tb,fb=tb[k],fb[k]
    ls=LombScargle(tb,fb); pw=ls.power(freq)
    i=np.argmax(pw); pbest=1/freq[i]
    # amplitude
    amp=np.sqrt(4*pw[i]*np.var(fb)) if False else None
    model=ls.model(tb,freq[i]); a=(model.max()-model.min())/2
    fap=ls.false_alarm_probability(pw[i])
    p654=pw[np.argmin(abs(1/freq-6.54))]
    out.append((int(sec),round(pbest,3),round(float(pw[i]),3),round(a*100,3),float(fap),round(float(p654),3)))
    print(col,sec,round(pbest,2),round(float(pw[i]),3),'amp%',round(a*100,3),'fap %.1e'%fap,'pow@6.54',round(float(p654),3))
  res[col]=out
json.dump(res,open('rot_sectors.json','w'))
