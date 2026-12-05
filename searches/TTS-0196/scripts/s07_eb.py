"""Is TIC 110107016's dip a 7.0609 d eclipsing pair? Fit period near 2x Gaia's, compare primary/secondary depth & width,
and check each of the 28 individual events (depth at each cycle, to see no single-event driver)."""
import sys, numpy as np
sys.path.insert(0,'scripts')
from transit import periodic, data
import s02_search as S
tic=110107016; L,src=S.load(tic); st=data.star(tic,gaia=False)
t,f,sd,info=periodic.prep(L,invert=False,star=st)
D=0.076; best=None
for P in np.arange(7.055,7.070,0.0002):
    for c in np.linspace(0,P,300,endpoint=False):
        d=np.abs(((t-c)/P+0.5)%1-0.5)*P<D/2
        if d.sum()<20: continue
        dep=1-np.median(f[d]); s=dep/(np.std(f[~d])/np.sqrt(d.sum()))
        if best is None or s>best[0]: best=(s,P,c,dep)
s,P,c,dep=best; print('best 2x period',P,'snr',round(s,1),'depth',round(dep*1e6))
for nm,ph in (('A (phase 0)',0),('B (phase .5)',.5)):
    d=np.abs(((t-c)/P-ph+0.5)%1-0.5)*P<D/2
    print(nm,d.sum(),round((1-np.median(f[d]))*1e6),'+-',round(np.std(f[~d])/np.sqrt(d.sum())*1e6))
# width: depth in windows of different half-widths around phase 0 and .5
for hw in (0.02,0.04,0.06,0.1):
    r=[]
    for ph in (0,.5):
        d=np.abs(((t-c)/P-ph+0.5)%1-0.5)*P<hw; r.append(round((1-np.median(f[d]))*1e6))
    print('halfwidth d',hw,r)
n=np.round((t-c)/(P/2)).astype(int); d=np.abs((t-c)-n*P/2)<D/2
print('events:'); 
for k in sorted(set(n[d])):
    m=d&(n==k); print(k, m.sum(), round((1-np.median(f[m]))*1e6))
