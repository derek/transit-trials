"""Per-sector eclipse timing of BB Men: primary and secondary minima timed separately (branch test)."""
import numpy as np, json
from scipy.interpolate import interp1d
P=0.2577053
rows=[]
# one template for all data: 2-minute sectors 61-69 (middle of the time span), refined period
z=np.load('data/spoc2min.npz'); k=(z['s']>=61)&(z['s']<=69); t,f=z['t'][k],z['f'][k]
ph=(t/P)%1; nb=400; b=(ph*nb).astype(int)
tm=np.array([np.median(f[b==i]) for i in range(nb)])
i0=np.argmin(tm); t0=(i0+0.5)/nb*P
phc=np.r_[np.arange(nb)+0.5]/nb
tmpl=interp1d(np.r_[phc-1,phc,phc+1],np.r_[tm,tm,tm],kind='cubic')
for src in ['spoc2min','tess-spoc']:
    z=np.load(f'data/{src}.npz'); t,f,s=z['t'],z['f'],z['s']
    for x in np.unique(s):
        if src=='tess-spoc' and any(r['sector']==x and r['src']=='spoc2min' for r in rows): continue
        k=s==x; tt,ff=t[k],f[k]
        if len(tt)<500: continue
        for branch,c in (('primary',0.0),('secondary',0.5)):
            phi=((tt-t0)/P-c+0.5)%1-0.5; w=np.abs(phi)<0.15
            if w.sum()<100: continue
            sh=np.linspace(-0.12*P,0.12*P,481); chi=[]
            for d in sh:
                m=tmpl((((tt[w]-d)/P)%1))
                A=np.vstack([m,np.ones_like(m)]).T; co,*_=np.linalg.lstsq(A,ff[w],rcond=None)
                chi.append(np.sum((ff[w]-A@co)**2))
            chi=np.array(chi); j=np.argmin(chi)
            if j<3 or j>len(sh)-4: continue
            pp=np.polyfit(sh[j-3:j+4],chi[j-3:j+4],2); best=-pp[1]/(2*pp[0])
            sig2=chi[j]/(w.sum()-3); err=np.sqrt(2*sig2/(2*pp[0]))
            rows.append(dict(src=src,sector=int(x),branch=branch,tmid=float(np.median(tt)),oc_s=float(best*86400),err_s=float(err*86400)))
json.dump(rows,open('data/eclipse_times_by_sector.json','w'),indent=1)
import collections
for r in sorted(rows,key=lambda r:(r['tmid'],r['branch'])): print(r['sector'],r['src'][:5],r['branch'][:3],round(r['tmid'],1),round(r['oc_s'],1),round(r['err_s'],2))
