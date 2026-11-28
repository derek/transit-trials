"""Plant fake flares (fast rise, 3-min exponential decay, after Davenport-style shapes simplified) and see how many the finder recovers."""
import sys, numpy as np, json
from scipy.ndimage import median_filter
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
P=11.718161; T0=2458329.5278-2457000
d=lc.lightcurve(38699429,'tess-spoc'); q=np.asarray(d['quality']).astype(int); keep=(q==0)|(q==512)
t=np.asarray(d['time'],float)[keep]; s=np.asarray(d['sector'])[keep]; f0=np.asarray(d['pdcsap_flux'],float)[keep]
ph=((t-T0)/P+0.5)%1-0.5; intr=np.abs(ph*P*24)<1.2
rng=np.random.default_rng(7)
def detect(f):
    times=[]
    for sec in np.unique(s):
        m=(s==sec)&np.isfinite(f)&~intr; tt=t[m]; ff=f[m]/np.nanmedian(f[m]); dt=np.median(np.diff(tt)); w=max(int(round(0.25/dt))|1,5)
        r=ff-median_filter(ff,size=w,mode='nearest'); sd=1.4826*np.median(np.abs(r-np.median(r)))
        times+=list(tt[r/sd>5])
    return np.array(times)
res={}
for ED in [20,40,80,160]:
    found={'30':[0,0],'10':[0,0],'3.3':[0,0]}
    for trial in range(4):
        f=f0.copy(); tinj=[]
        for sec in np.unique(s):
            m=np.where((s==sec)&np.isfinite(f0)&~intr)[0]
            for k in range(3):
                tp=t[rng.choice(m[50:-50])]; tau=3/1440  # 3-min decay
                A=ED/(tau*86400)  # amplitude so integral = ED
                # cadence-averaged exponential from tp
                dt=np.median(np.diff(t[m])); tt=t[m]
                lo=np.clip((tt-dt/2-tp)/tau,0,None); hi=np.clip((tt+dt/2-tp)/tau,0,None)
                prof=A*tau*(np.exp(-lo)-np.exp(-hi))/dt
                f[m]+=prof*np.nanmedian(f0[m]); tinj.append((tp,sec,dt))
        det=detect(f)
        for tp,sec,dt in tinj:
            key={30:'30',10:'10'}.get(int(round(dt*1440)),'3.3')
            found[key][1]+=1
            if np.any(np.abs(det-tp)<1.5*dt): found[key][0]+=1
    res[ED]={k:round(a/b,2) for k,(a,b) in found.items()}
    print('ED',ED,'s recovered fraction by cadence (min):',res[ED])
json.dump(res,open('flare_injection.json','w'),indent=1)
