import sys, time, numpy as np
sys.path.insert(0, '.')
import disrupt as D
t = time.time()
a0, sv, s = D.simulate(4000, 10, 0, 0, 0, 100, 1.2, 1)
print('no perturbers: survive', sv.mean(), '(only tide kills a>~', 1.7*1.2**(1/3)/ (1+0.0) / D.AU/2, 'AU)', time.time()-t)
t = time.time()
a0, sv, s = D.simulate(8000, 10, 0.1, 0, 0, 100, 1.2, 2)
print('rho=0.1 stars', time.time()-t)
for lo, hi in [(3e3,6e3),(6e3,1e4),(1e4,2e4),(2e4,3e4),(3e4,5e4),(5e4,1e5),(1e5,2e5)]:
    m = (a0>=lo)&(a0<hi); print(f'a0 {lo:.0e}-{hi:.0e}: survive {sv[m].mean():.3f}  n={m.sum()}')
