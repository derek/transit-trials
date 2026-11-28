import sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
import numpy as np
from astropy.timeseries import LombScargle
R=json.load(open('lcan.json')); out={}
for t,r in R.items():
    t=int(t); d=lc.lightcurve(t,'qlp'); m=(d['quality']==0)&np.isfinite(d['kspsap_flux'])
    T=d['time'][m]; F=d['kspsap_flux'][m].copy(); S=d['sector'][m]
    for k in np.unique(S): F[S==k]/=np.nanmedian(F[S==k])
    Ph=r['P']/2; t0=r['t0']
    # residual after pure P/2 sinusoid: any extra at P (eclipse-like) ?
    ph=((T-t0)/r['P'])%1
    rows=[]
    for k in np.unique(S):
        mm=S==k
        if mm.sum()<200: continue
        x=2*np.pi*((T[mm]-t0)/Ph)
        A=np.vstack([np.ones(mm.sum()),np.cos(x),np.sin(x)]).T
        co,*_=np.linalg.lstsq(A,F[mm],rcond=None); rs=np.std(F[mm]-A@co); e=rs*np.sqrt(2/mm.sum())
        amp=np.hypot(co[1],co[2]); phs=np.degrees(np.arctan2(-co[2],co[1]))
        rows.append((int(k),float(np.median(T[mm])),float(amp),float(phs),float(np.degrees(e/amp)),float(e)))
    rows=np.array(rows)
    # best period per TESS year group
    grp={}
    for lo,hi,name in [(0,30,'y2 S14-26'),(30,62,'y4 S40-60'),(62,200,'y6+ S73+')]:
        mm=(S>=lo)&(S<hi)
        if mm.sum()<1000: continue
        f0=1/Ph; fr=np.linspace(f0*0.99,f0*1.01,20001); pw=LombScargle(T[mm],F[mm]).power(fr)
        grp[name]=float(1/fr[np.argmax(pw)])
    o=dict(halfP=Ph,amp_min=float(rows[:,2].min()),amp_max=float(rows[:,2].max()),amp_med=float(np.median(rows[:,2])),
           phase_deg_std=float(np.std(((rows[:,3]+90)%180)-90)) , phase_range=[float(rows[:,3].min()),float(rows[:,3].max())],
           med_phase_err_deg=float(np.median(rows[:,4])),period_by_year=grp,per_sector=rows.round(5).tolist())
    out[t]=o
    print('=====',t,'P/2=%.6f'%Ph); print('sector  amp(ppt)  phase(deg)  +/-')
    for row in rows: print('%3d %8.2f %8.1f %6.1f'%(row[0],row[2]*1e3,row[3],row[4]))
    print('period by year:',grp)
json.dump(out,open('coherence.json','w'),indent=1)
