import sys, numpy as np
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
PA=np.radians(23.0)   # primary -> neighbour direction, east of north (ra, dec offsets 1917 mas)
for name,f in (('primary','passes_noexs.npz'),('neighbour','nb_noexs.npz')):
    d=dict(np.load(f)); t_ref=float(np.mean(d['t']))
    chi0,beta=G.lin_fit(d,None,t_ref=t_ref)
    M=G.design(d,None,t_ref=t_ref); res=d['w']-M@beta
    # along-scan unit vector in (dRA*, dDec) = (sin psi, cos psi); neighbour direction = (sin PA, cos PA)
    proj=np.sin(d['psi'])*np.sin(PA)+np.cos(d['psi'])*np.cos(PA)
    c=np.corrcoef(proj,res)[0,1]
    k=np.polyfit(proj,res,1)
    print(f'{name}: n={len(res)} single-star residual rms {res.std():.3f} mas; correlation with direction-to-other-star {c:+.2f}; slope {k[0]:+.3f} mas per unit projection; rms after removing that term {np.std(res-np.polyval(k,proj)):.3f}')
