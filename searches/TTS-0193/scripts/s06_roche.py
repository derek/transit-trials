"""Rough size check (information only): does the visible star fit inside its Roche lobe if the dark partner is as heavy as Gaia's
3-sigma LOWER bound on the mass ratio (partner/visible)? Needs TIC radius and mass. Eggleton (1983) lobe; Kepler a."""
import numpy as np, pandas as pd
s = pd.read_csv('data/sample.csv'); rows = []
for r in s.itertuples():
    row = dict(tic=r.tic, P=r.period, rad=r.rad, mass=r.mass, q3=r.mod_min_mass_ratio_three_sigma)
    if np.isfinite(r.rad) and np.isfinite(r.mass):
        Mt = r.mass * (1 + r.mod_min_mass_ratio_three_sigma); a = 4.208 * (Mt * r.period**2) ** (1/3)
        q = 1 / r.mod_min_mass_ratio_three_sigma; RL = 0.49 * q**(2/3) / (0.6 * q**(2/3) + np.log(1 + q**(1/3)))
        row.update(a_rsun=a, R_over_a=r.rad / a, lobe_over_a=RL, fills_lobe=bool(r.rad / a > RL))
    else: row['note'] = 'no TIC mass or radius: not measured'
    rows.append(row)
d = pd.DataFrame(rows); d.to_csv('data/roche.csv', index=False); print(d.round(3).to_string())
