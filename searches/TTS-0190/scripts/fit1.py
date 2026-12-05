import sys, json, time, numpy as np
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0,'/home/user/work/ep')
import bh_gb5 as G
from common import elements
d=dict(np.load('passes_noexs.npz'))
print('n',len(d['t']),'baseline d',d['t'].max()-d['t'].min())
t=time.time()
best=G.fit_orbit(d,n_starts=30,seed=3,pmin=10.0)
print({k:(round(v,4) if isinstance(v,float) else v) for k,v in best.items() if not isinstance(v,(list,np.ndarray))}, round(time.time()-t),'s')
print('elements a0,incl,node,omega', elements(best['A'],best['B'],best['F'],best['G']))
json.dump({k:(float(v) if isinstance(v,(float,np.floating)) else v) for k,v in best.items() if not isinstance(v,np.ndarray)},open('fit1.json','w'),default=str)
