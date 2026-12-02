"""95% cap on a sine-wave velocity swing K from Gaia DR4 all_source_rvs summary numbers (no dated speeds).
Simulates N speeds at random times over the span, with Gaussian noise = mean error, plus K sin(2 pi t/P + phi);
K95 = smallest K for which 95% of simulations give a scatter above the observed one.
usage: kcap.py N STD MEAN_ERR SPAN_D PERIOD_D"""
import sys, numpy as np
N, std, err, span, P = int(sys.argv[1]), *map(float, sys.argv[2:6])
rng = np.random.default_rng(0)
def frac_above(K, n=4000):
    t = rng.uniform(0, span, (n, N)); ph = rng.uniform(0, 2*np.pi, (n, 1))
    v = K*np.sin(2*np.pi*t/P + ph) + rng.normal(0, err, (n, N))
    return (v.std(axis=1, ddof=1) > std).mean()
Ks = np.arange(0, 40, 0.05)
for K in Ks:
    if frac_above(K) >= 0.95: print(f"K95 {K:.2f} km/s (N {N}, std {std}, err {err}, P {P} d)"); break
