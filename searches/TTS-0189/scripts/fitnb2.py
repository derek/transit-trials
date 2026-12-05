import sys, numpy as np
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0,'/home/user/work/ep')
import bh_gb5 as G
from common import elements
for name,f in (('neighbour','nb_noexs.npz'),):
    d=dict(np.load(f))
    best=G.fit_orbit(d,n_starts=20,seed=4,pmin=1.2)
    print(name,'pmin 1.2 d:',{k:(round(v,4) if isinstance(v,float) else v) for k,v in best.items() if k in('period','e','a0','chi2','dchi2')})
    rng=np.random.default_rng(3); g=[G.fit_orbit(G.shuffled_copy(d,rng),n_starts=6,seed=k,pmin=1.2)['dchi2'] for k in range(40)]
    print('null dchi2 median %.0f max %.0f of 40; real %.0f -> %s'%(np.median(g),max(g),best['dchi2'],'above every shuffle' if best['dchi2']>max(g) else 'inside the null range'))
