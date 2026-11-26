# One summary figure: candidate 1 (each transit, own photometry), candidate 2 folds (all data vs Sector 110 only).
import sys,os,json; sys.path.insert(0,'.')
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from cfg import STARS
fig,ax=plt.subplots(2,5,figsize=(16,6.5))
ev=json.load(open(os.path.expanduser('~/work/out/evfit_A_tc.json')))
z=np.load(os.path.expanduser('~/work/data/lc_402710280_tc.npz')); t,f=z['t'],z['f']
for a,e in zip(ax[0],ev):
    x=(t-e['tc_btjd'])*24; m=np.abs(x)<12; xb=np.round(x[m]/0.33)*0.33
    u,iv=np.unique(xb,return_inverse=True); fb=np.bincount(iv,f[m])/np.bincount(iv)
    a.plot(x[m],(f[m]-1)*1e6,'.',ms=1,color='0.75'); a.plot(u,(fb-1)*1e6,'o',ms=3,color='C0')
    a.set_ylim(-4000,2000); a.set_title(f"TIC 402710280  S{e['sector']}\n{e['depth_ppm']:.0f}±{e['depth_err_ppm']:.0f} ppm, O−C {e['oc_min']:+.0f} min",fontsize=9); a.set_xlabel('hours from mid-transit')
ax[0][0].set_ylabel('flux − 1 (ppm)')
z=np.load(os.path.expanduser('~/work/data/lc_4206066_tc.npz')); t,f,s=z['t'],z['f'],z['sector']
for j,(k,sel,lab) in enumerate([('B',s<110,'S6+S32+S98'),('B',s==110,'S110 only (new)'),('C',s<110,'S6+S32+S98'),('C',s==110,'S110 only (new)')]):
    S=STARS[k]; a=ax[1][j]; tt,ff=t[sel],f[sel]
    for k2,s2 in STARS.items():
        if s2['tic']==4206066 and k2!=k and s2['T0']:
            x2=(((tt-s2['T0'])/s2['P']+0.5)%1-0.5)*s2['P']; mm=np.abs(x2)>0.6*s2['dur']+0.01; tt,ff=tt[mm],ff[mm]
    x=(((tt-S['T0'])/S['P']+0.5)%1-0.5)*S['P']*24; m=np.abs(x)<6; xb=np.round(x[m]/0.25)*0.25
    u,iv=np.unique(xb,return_inverse=True); fb=np.bincount(iv,ff[m])/np.bincount(iv)
    a.plot(x[m],(ff[m]-1)*1e6,'.',ms=1,color='0.8'); a.plot(u,(fb-1)*1e6,'o',ms=3,color='C1')
    a.set_ylim(-2500,1500); a.set_title(f"TIC 4206066 {S['P']:.2f} d, {lab}",fontsize=9); a.set_xlabel('hours from predicted mid-transit')
ax[1][0].set_ylabel('flux − 1 (ppm)')
a=ax[1][4]; a.axis('off')
a.text(0,0.95,'Own TESScut photometry\n(not the authors\' or NASA\'s).\nSector 110 (Nov 2026) was not\navailable to either author.\n\nTop: 5 transits incl. Sector 66,\nwhich the author excluded.',va='top',fontsize=9)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=110)
