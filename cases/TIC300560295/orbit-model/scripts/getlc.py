"""Fetch all SPOC 2-minute light curves of TIC 300560295 through the shared cache and save one
per-sector-normalised array (WORK/lc2min.npz). Run first."""
import os, sys; WORK=os.environ.get('T3_WORK','work')
sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..','tools'))
import lccache as lc, numpy as np
d=lc.lightcurve(300560295,'spoc2min'); g=d.good()
t=np.array(g['time']); f=np.array(g['pdcsap_flux']); e=np.array(g['pdcsap_flux_err']); s=np.array(g['sector'])
m=np.isfinite(t)&np.isfinite(f); t,f,e,s=t[m],f[m],e[m],s[m]
for sec in np.unique(s):
    w=s==sec; md=np.median(f[w]); f[w]/=md; e[w]/=md
os.makedirs(WORK,exist_ok=True); np.savez(os.path.join(WORK,'lc2min.npz'),t=t,f=f,e=e,s=s)
print(len(t),'cadences in',len(np.unique(s)),'sectors:',sorted(set(int(x) for x in s)))
