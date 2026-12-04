"""Controls for s01_fit.py: (a) decoy timing orbits (random periastron time and omega, same P, e, amplitude) -> how well does a
wrong-phase orbit fit DR4's acceleration + jerk? (b) real orbit with P, A, e and pair mass varied within their errors."""
import json, sys, numpy as np
from s01_fit import *
rng = np.random.default_rng(7)
def best_of(P=P_D, e=E, w=W, tp=TP, A=A_MIN, m12=1.9, ni=24, nO=48):
    R = grid(m12=m12, P=P, e=e, w=w, tp=tp, A=A, ni=ni, nO=nO)
    if len(R) == 0: return None
    j = np.argmin(R[:, 3]); return R[j]
mode = sys.argv[1]; N = int(sys.argv[2])
out = []
for n in range(N):
    if mode == 'decoy':
        tp = TP + rng.uniform(0, P_D); w = rng.uniform(0, 2*np.pi)
        b = best_of(tp=tp, w=w)
        if b is not None: out.append(dict(tp=tp, w=w, inc=b[0], Om=b[1], k=b[2], chi2=b[3], m3=b[4]))
    else:
        P = P_D*(1 + rng.normal(0, 0.27/15.93)); A = A_MIN + rng.normal(0, 0.50); e = E + rng.normal(0, 0.0114); m12 = rng.uniform(1.6, 2.4)
        b = best_of(P=P, A=A, e=e, m12=m12)
        if b is not None: out.append(dict(P=P, A=A, e=e, m12=m12, inc=b[0], Om=b[1], k=b[2], chi2=b[3], m3=b[4]))
    if n % 10 == 0: json.dump(out, open(f'../data/{mode}.json', 'w'))
json.dump(out, open(f'../data/{mode}.json', 'w'))
c = np.array([r['chi2'] for r in out]); k = np.array([r['k'] for r in out])
print(mode, len(out), 'chi2 median', np.median(c), 'frac chi2<=5.94:', np.mean(c <= 5.94), ' with |k|<=0.13:', np.mean((c <= 5.94) & (np.abs(k) <= 0.13)))
