import sys, json, numpy as np
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0,'/home/user/work/ep')
import bh_gb5 as G
from common import elements
d=dict(np.load('nb_noexs.npz')); n=len(d['t']); print('n',n,'median sigma',np.median(d['sig']))
best=G.fit_orbit(d,n_starts=30,seed=2,pmin=5.0)
print({k:(round(v,4) if isinstance(v,float) else v) for k,v in best.items()})
print('elements a0,incl,node,omega',elements(best['A'],best['B'],best['F'],best['G']))
print('chi2 single %.1f (dof %d); orbit chi2 %.1f (dof %d); excess scatter factor single sqrt(chi2/dof)=%.1f'%(best['chi2_single'],n-5,best['chi2'],n-12,np.sqrt(best['chi2_single']/(n-5))))
rng=np.random.default_rng(11); g=[]
for k in range(60):
    dd=G.shuffled_copy(d,rng); r=G.fit_orbit(dd,n_starts=8,seed=k,pmin=5.0); g.append(r['dchi2'])
print('shuffled-null dchi2: median %.1f max %.1f of 60; real dchi2 %.1f'%(np.median(g),max(g),best['dchi2']))
