"""The outer orbit for the orbit player (site/tools/make_orbit_sim.py, 'file' option): Gaia DR4's orbit of the
bright star turned into the eclipsing pair's light-travel swing. The pair moves opposite to the bright star
(w + 180 degrees) on an orbit M1/M2 times larger (Gaia DR4 nss_masses: 2.77 and 2.39 Suns).
Note: the player draws only the light delay; the timing swing seen is mostly the bright star's pull (data/dynamical_fit.json).
    -> orbit-model/data/outer_from_gaia_dr4.json"""
import os, json, numpy as np, pandas as pd
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
r = pd.read_csv(os.path.join(C, 'gaia_dr4/nss_two_body_orbit.csv')).iloc[0]
M = pd.read_csv(os.path.join(C, 'gaia_dr4/nss_masses.csv')).iloc[0]
P, e, K = float(r.period), float(r.eccentricity), float(r.semi_amplitude_primary)
a1sini_AU = K * P * 86400 * np.sqrt(1 - e * e) / (2 * np.pi) / 1.495978707e8
apair_AU = a1sini_AU * float(M.m1) / float(M.m2)
out = dict(P2=P, tp=936.875 + float(r.t_periastron), e=e, w=float(np.radians(float(r.arg_periastron) + 180) % (2 * np.pi)),
           A_min=apair_AU * 499.004784 / 60, tilt_deg=float(r.inclination), source='gaia_dr4/nss_two_body_orbit.csv, gaia_dr4/nss_masses.csv',
           note='pair light-travel semi-amplitude (a_pair sin i / c), pair on the far side from the bright star')
os.makedirs(os.path.join(C, 'orbit-model/data'), exist_ok=True)
json.dump(out, open(os.path.join(C, 'orbit-model/data/outer_from_gaia_dr4.json'), 'w'), indent=1)
print(out)
