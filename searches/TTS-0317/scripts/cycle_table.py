"""Cycle-by-cycle timing of Veil's fades against the 108.78-day window (run from searches/TTS-0317; needs astropy).
Prints one row per cycle with data and the faded nights inside/outside the window by era; writes cycle_table.md."""
import csv, numpy as np, os
from astropy.time import Time
D='data'; P=108.78; T0=59998.19; W=22
pts=[]
for r in csv.DictReader(open(f'{D}/combined_dimming.csv')):
    pts.append((float(r['mjd']),float(r['dmag_below_baseline']),'Gaia' if r['band']=='GaiaG' else 'ZTF'))
cat=list(csv.DictReader(open(f'{D}/catalina_csdr2.csv')))
med=float(np.median([float(x['Mag']) for x in cat]))
pts+=[(float(x['MJD']),float(x['Mag'])-med,'Catalina') for x in cat]
N=[]
for s in ('Catalina','Gaia','ZTF'):
    a=np.array([(t,d) for t,d,ss in pts if ss==s]); n=np.round(a[:,0])
    for u in np.unique(n): N.append((a[n==u,0].mean(),float(np.median(a[n==u,1])),s))
N.sort(); t=np.array([x[0] for x in N]); dm=np.array([x[1] for x in N]); sv=np.array([x[2] for x in N])
k=np.round((t-T0)/P).astype(int); off=t-(T0+k*P); dim=dm>=0.3
rows=[]
for kk in np.unique(k):
    m=k==kk; d=m&dim
    c=Time(T0+kk*P,format='mjd').strftime('%Y-%m-%d')
    if d.sum():
        i=np.where(d)[0]; j=i[np.argmax(dm[i])]
        lost=100*(1-10**(-0.4*dm[j]))
        rows.append((kk,c,m.sum(),(m&(abs(off)<=W)).sum(),d.sum(),round(off[i].min()),round(off[i].max()),round(off[j]),round(lost),(d&(abs(off)>W)).sum(),'/'.join(sorted(set(sv[m])))))
    else:
        rows.append((kk,c,m.sum(),(m&(abs(off)<=W)).sum(),0,None,None,None,None,0,'/'.join(sorted(set(sv[m])))))
for r in rows: print(*r,sep=' | ')
# summary of deepest-night offsets by era
import statistics as st
for lab,a,b in (('2005-2013',53000,56600),('2014-2019',56600,58849),('2020-2023',58849,60310),('2024-2025',60310,62000)):
    m=(t>=a)&(t<b); d=m&dim
    o=off[d]
    print(lab,'nights',m.sum(),'dimmed',d.sum(),'median off',round(float(np.median(o)),1) if d.sum() else None,'in-window dimmed',(d&(abs(off)<=W)).sum(),'>22 late',(d&(off>W)).sum(),'>22 early',(d&(off<-W)).sum(), 'beyond 36d (1/3 orbit)',(d&(abs(off)>36.3)).sum())
print('all dimmed beyond 1/3 orbit:',[(Time(x,format='mjd').strftime('%Y-%m-%d'),round(o),round(100*(1-10**(-0.4*q))),s) for x,o,q,s in zip(t[dim&(abs(off)>36.3)],off[dim&(abs(off)>36.3)],dm[dim&(abs(off)>36.3)],sv[dim&(abs(off)>36.3)])])
print()
for lab,a,b in (('2005-2009',53000,55197),('2010-2014',55197,57023),('2015-2019',57023,58849),('2020-2025',58849,62000)):
    m=(t>=a)&(t<b); i=m&(abs(off)<=W); o=m&(abs(off)>W)
    print(lab,'in',(i&dim).sum(),'/',i.sum(),'out',(o&dim).sum(),'/',o.sum(), 'cycles with fade',len(set(k[m&dim])),'of which deepest in window',sum(1 for kk in set(k[m&dim]) if abs(off[(k==kk)&dim][np.argmax(dm[(k==kk)&dim])])<=W))
out=['# Veil: every 109-day cycle with data, 2005 to 2025','',
'Made 10 Dec 2026 from data/catalina_csdr2.csv and data/combined_dimming.csv (same nights as numbers.json). Rhythm 108.78 d, centre MJD 59998.19, window 22 days either side. "Faded" = night at least 0.3 mag (24%) below normal. Negative days = before the window centre (early), positive = after (late). Half an orbit is 54 days.','',
'| Window centre | Survey | Nights | Nights in window | Faded nights | Faded nights outside window | Fades seen from/to (days) | Deepest night (days from centre) | Light lost then |','|---|---|---|---|---|---|---|---|---|']
for r in rows:
    kk,c,n,nin,nd,lo,hi,dj,lost,nout,s=r
    out.append(f'| {c} | {s} | {n} | {nin} | {nd} | {nout} | '+(f'{lo:+d} to {hi:+d} | {dj:+d} | {lost}% |' if nd else 'none | | |'))
open('cycle_table.md','w').write('\n'.join(out)+'\n')
