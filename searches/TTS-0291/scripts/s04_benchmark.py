"""Model benchmark (PLAN.md): no perturbers -> only the tide acts; rho_star=0.1 Msun/pc3, 10 Gyr -> 50% survival near 0.1 pc (2e4 AU)."""
import sys, json, numpy as np
sys.path.insert(0, '.'); import disrupt as D
a0, sv, s = D.simulate(40000, 10, 0, 0, 0, 100, 1.2, 1)
tide_only = {f'{lo:.0e}-{hi:.0e}': float(sv[(a0 >= lo) & (a0 < hi)].mean()) for lo, hi in [(1.5e3, 1e5), (1e5, 1.5e5), (1.5e5, 3e5)]}
a0, sv, s = D.simulate(60000, 10, 0.1, 0, 0, 100, 1.2, 2)
edges = np.logspace(3.3, 5.3, 15); mid = np.sqrt(edges[:-1] * edges[1:])
frac = np.array([sv[(a0 >= lo) & (a0 < hi)].mean() for lo, hi in zip(edges[:-1], edges[1:])])
half = float(np.interp(0.5, frac[::-1], mid[::-1]))
out = {'tide_only_survival': tide_only, 'disc_rho0.1_survival_by_a0_AU': dict(zip([f'{m:.0f}' for m in mid], frac.round(3).tolist())),
       'a_half_survival_AU': half, 'a_half_survival_pc': half * D.AU, 'textbook_pc': 0.1, 'within_factor_3': bool(1/3 < half * D.AU / 0.1 < 3)}
json.dump(out, open('../data/benchmark.json', 'w'), indent=1); print(out)
