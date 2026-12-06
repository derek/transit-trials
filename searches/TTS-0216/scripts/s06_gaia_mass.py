"""TIC 165428213: companion mass implied by Gaia DR4's astrometric orbit (row saved in searches/TTS-0152/data/sample.csv),
assuming a dark companion (a lit one must be heavier), host mass from the TIC (1.61 Msun). Also e*cos(w) and e*sin(w)
implied by the eclipses (phase of the second eclipse; durations), standard small-e approximations."""
import json, numpy as np, pandas as pd
r = pd.read_csv('../TTS-0152/data/sample.csv', dtype={'source_id': str})
r = r[r.source_id == '3917946000082103936'].iloc[0]
M1, plx, a0, P = float(r['mass']), float(r.parallax), float(r.a0 if pd.notna(r.a0) else r.semi_major_axis), float(r.period)
a0_au = a0 / plx; Pyr = P / 365.25
m2 = 0.1
for _ in range(100):
    a = ((M1 + m2) * Pyr ** 2) ** (1 / 3); m2 = a0_au / a * (M1 + m2)
phase2 = 0.3177; d1, d2 = 13.0, 5.0   # hours: primary from s02 profile (points >1% deep), second from s03 profile
ecosw = np.pi / 2 * (phase2 - 0.5); esinw = (d2 - d1) / (d2 + d1)
out = dict(host_mass_tic=M1, parallax_mas=plx, a0_mas=a0, a0_au=a0_au, total_sep_au=a, companion_mass_dark=m2,
           gaia_e=float(r.eccentricity), gaia_incl=float(r.inclination), gaia_incl_err=float(r.inclination_error), gaia_significance=float(r.significance),
           ecl_ecosw=ecosw, ecl_esinw_rough=esinw, ecl_e_min=abs(ecosw), ecl_e_rough=float(np.hypot(ecosw, esinw)),
           radius_ratio_from_flat_bottom=float(np.sqrt(0.114)), host_radius_tic=float(r.rad), companion_radius_rsun=float(np.sqrt(0.114) * r.rad))
print(json.dumps(out, indent=1)); json.dump(out, open('data/gaia_mass_165428213.json', 'w'), indent=1)
