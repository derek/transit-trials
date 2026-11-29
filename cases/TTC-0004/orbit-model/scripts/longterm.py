"""Is the best-fit system stable? Integrate 10,000 years (WHFast, 0.2-d steps) and report the range of the
inner and outer orbits' size and eccentricity, and the inner orbit's tilt to the sky (which sets eclipse depth)."""
import os
import sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from dyn import *
p = np.array(json.load(open(sys.argv[1]))); sim, d, m1, m2 = build(p, dt=0.2)
out = []
for t in np.linspace(TREF, TREF + 3.6525e6, 4001):
    sim.integrate(t); o1 = sim.particles[1].orbit(primary=sim.particles[0]); o2 = sim.particles[2].orbit(primary=sim.com(last=2))
    out.append((t, o1.a, o1.e, np.degrees(o1.inc), o2.a, o2.e))
o = np.array(out)
res = dict(years=10000, a1=[o[:, 1].min(), o[:, 1].max()], e1=[o[:, 2].min(), o[:, 2].max()], i1_sky=[o[:, 3].min(), o[:, 3].max()],
           a2=[o[:, 4].min(), o[:, 4].max()], e2=[o[:, 5].min(), o[:, 5].max()],
           eclipsing_fraction_of_time=float(np.mean(np.abs(90 - o[:, 3]) < np.degrees(np.arcsin((1.42 + 0.6) * RSUN / o[:, 1])))))
# when do eclipses stop/peak in the next centuries (inner tilt crossing edge-on)
res['i1_sky_first_300yr'] = [[float((t - TREF) / 365.25 + 2022.2), float(i)] for t, i in o[:121:6, [0, 3]]]
json.dump(res, open(sys.argv[2], 'w'), indent=1, default=float); print(json.dumps({k: v for k, v in res.items() if k != 'i1_sky_first_300yr'}, default=float))
print(res['i1_sky_first_300yr'][:12])
