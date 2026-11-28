import sys, numpy as np, json
from astropy.timeseries import LombScargle
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
P=11.718161; T0=2458329.5278-2457000
d=lc.lightcurve(38699429,'tess-spoc'); g=d.good()
t=np.asarray(g['time'],float); s=np.asarray(g['sector']); f=np.asarray(g['pdcsap_flux'],float)
ph=((t-T0)/P+0.5)%1-0.5; intr=np.abs(ph*P*24)<1.5
secs={}
for sec in np.unique(s):
    m=(s==sec)&~intr&np.isfinite(f)
    tt=t[m]; ff=f[m]/np.nanmedian(f[m])-1
    b=np.floor((tt-tt.min())*48).astype(int); n=np.bincount(b); k=n>0
    tb=(np.bincount(b,tt)[k]/n[k]); fb=(np.bincount(b,ff)[k]/n[k])
    med=np.median(fb); mad=1.4826*np.median(np.abs(fb-med)); k=np.abs(fb-med)<5*mad
    secs[int(sec)]=(tb[k],fb[k])
# stitched periodogram (as vet.rotation does)
T=np.concatenate([v[0] for v in secs.values()]); F=np.concatenate([v[1] for v in secs.values()])
ls=LombScargle(T,F); fr,pw=ls.autopower(minimum_frequency=1/15,maximum_frequency=12,samples_per_peak=5)
o=np.argsort(pw)[::-1]
print('stitched top peaks:'); seen=[]
for i in o:
    p=1/fr[i]
    if all(abs(p-q)/q>0.03 for q in seen): seen.append(p); print(round(p,3), round(float(pw[i]),4), 'FAP %.1e'%ls.false_alarm_probability(pw[i]))
    if len(seen)>=8: break
# injection recovery, per-sector criterion
rng=np.random.default_rng(1)
freq=np.linspace(1/14,1/0.3,8000)
def recovered(Pi,A):
    hits=0; n=0
    for sec,(tb,fb) in secs.items():
        if tb.max()-tb.min()<1.5*Pi: continue
        n+=1
        y=fb+A*np.sin(2*np.pi*(tb/Pi+rng.random()))
        l=LombScargle(tb,y); pw=l.power(freq); i=np.argmax(pw)
        if abs(1/freq[i]-Pi)/Pi<0.1 and l.false_alarm_probability(pw[i])<1e-3: hits+=1
    return hits/max(n,1), n
grid={}
for Pi in [0.5,1,2,4,6.54,8,10,13]:
    row=[]
    for A in [0.0005,0.001,0.002,0.003,0.005]:
        fr_,n=recovered(Pi,A); row.append(round(fr_,2))
    grid[Pi]=row; print('P',Pi,'semi-amp 0.05/0.1/0.2/0.3/0.5%:',row,'sectors',n)
json.dump({'stitched_peaks':[float(x) for x in seen],'inj_grid':{str(k):v for k,v in grid.items()},'amps':[0.0005,0.001,0.002,0.003,0.005]},open('rot_inj.json','w'))
