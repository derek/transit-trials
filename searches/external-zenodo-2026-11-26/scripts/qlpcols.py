# Depth of each event of signal A in every QLP flux column (raw sap, kspsap, det small/large apertures),
# simple fixed-time box (shape-free) with linear local baseline. Tests aperture-dependent dilution.
import sys; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,'.')
import numpy as np, lccache as lc
from cfg import STARS
S=STARS['A']; d=lc.lightcurve(S['tic'],'qlp'); g=d.good()
tcs={39:2384.6094,93:3838.1847,100:4092.5845,102:4128.9446}
t=np.asarray(g['time']); sec=np.asarray(g['sector'])
for col in ['sap_flux','kspsap_flux','det_flux','det_flux_sml','det_flux_lag','kspsap_flux_sml','kspsap_flux_lag','sys_rm_flux']:
    f=np.asarray(g[col],float); row=[]
    for s,tc in tcs.items():
        w=(np.abs(t-tc)<0.8)&np.isfinite(f)
        x=t[w]-tc; y=f[w]/np.nanmedian(f[w]); i=np.abs(x)<0.4*S['dur']; o=np.abs(x)>0.6*S['dur']
        if i.sum()<5: row.append('  n/a'); continue
        A=np.vstack([np.ones(o.sum()),x[o],x[o]**2]).T; a=np.linalg.lstsq(A,y[o],rcond=None)[0]
        base=a[0]+a[1]*x[i]+a[2]*x[i]**2; dep=np.mean(base-y[i]); e=np.std(y[o]-A@a)/np.sqrt(i.sum())
        row.append(f'S{s}:{dep*1e6:6.0f}±{e*1e6:3.0f}(n{i.sum()})')
    print(f'{col:16s}',' '.join(row))
# QLP coverage around the S100 event
w=np.abs(t-4092.5845)<0.5; print('S100 QLP good cadences within 0.5 d:',w.sum(), 'times', np.round(t[w][[0,-1]],3) if w.any() else '')
q=np.asarray(d.data['time']) if hasattr(d,'data') else None
