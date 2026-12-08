"""Gaia DR4 AstroSpectroSB1 row of Gaia DR3 3106398254331985152 (data/gaia_dr4_orbit_row.csv, Heidelberg TAP 8 Dec 2026):
mass function, companion mass for the TIC host mass, and the second-eclipse phase the orbit predicts (small-e formula)."""
import json, numpy as np, pandas as pd
s = pd.read_csv('data/gaia_dr4_orbit_row.csv', index_col=0, dtype=str).iloc[:, 0].dropna()
g = lambda k: float(s[k])
P, K, e, w, inc = g('period'), g('semi_amplitude_primary'), g('eccentricity'), np.radians(g('arg_periastron')), g('inclination')
fm = 1.0361e-7 * K ** 3 * P * (1 - e ** 2) ** 1.5       # solar masses (K km/s, P days)
M1 = 1.8                                                  # F0 host, TIC radius 1.81, assumed mass (not measured)
m2 = 0.5
for _ in range(200):
    m2 = (fm * (M1 + m2) ** 2 / np.sin(np.radians(inc)) ** 3) ** (1 / 3)
ecosw = e * np.cos(w); pred = 0.5 + 2 * ecosw / np.pi
out = dict(period=P, K1_kms=K, e=e, e_err=g('eccentricity_error'), omega_deg=g('arg_periastron'), incl_deg=inc, incl_err=g('inclination_error'),
           mass_function_msun=fm, host_mass_assumed=M1, companion_mass_msun=m2, ecosw=ecosw, second_eclipse_phase_predicted=pred,
           second_eclipse_phase_seen=0.461, phase_error_from_e_err=2 * g('eccentricity_error') / np.pi * abs(np.cos(w)))
json.dump(out, open('data/gaia_orbit_check.json', 'w'), indent=1); print(json.dumps(out, indent=1))
