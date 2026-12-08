"""C-0010: do Gaia's two orbit solutions for TIC 165428213 agree with the eclipse timings?
Inputs: data/nss_two_body_orbit_165428213.csv (Gaia DR4 nss_two_body_orbit, ESA TAP, 2 rows: SB1 and Orbital) and
data/eclipse_timing_165428213.json (s01). Edge-on assumed. Transit (deep, companion in front of the F star) at true anomaly
f = 90 deg - w, occultation (shallow) at f = 270 deg - w, w = argument of periastron of the F star's orbit (the
exoplanet/RV convention). Both w and w+180 are tried because Gaia's sign convention is not checked here.
Phase gap from Kepler's equation; duration ratio (occultation/transit) ~ (1 + e sin w)/(1 - e sin w) (ignores impact parameter).
Predictions are drawn from each solution's published errors (normal, e kept in 0..0.95, 20,000 draws).
Control: the same numbers for (e, w) drawn from a flat prior (e 0-0.9, w 0-360): how often chance alone gives a phase gap inside the same tolerance."""
import json, numpy as np, pandas as pd
rng = np.random.default_rng(7)
nss = pd.read_csv('data/nss_two_body_orbit_165428213.csv', dtype={'source_id': str})
tm = json.load(open('data/eclipse_timing_165428213.json'))['real']
P = 24.385158419872177
gap_h = tm['secondary']['centre_h'] - tm['primary']['centre_h']
obs_phase = 0.3177 + gap_h / (24 * P); obs_phase_err = np.hypot(tm['primary']['centre_err_h'], tm['secondary']['centre_err_h']) / (24 * P)
obs_ratio = tm['secondary']['total_h'] / tm['primary']['total_h']
obs_ratio_err = obs_ratio * np.hypot(tm['secondary']['total_err_h'] / tm['secondary']['total_h'], tm['primary']['total_err_h'] / tm['primary']['total_h'])
def M_of(f, e):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2)); return (E - e * np.sin(E)) % (2 * np.pi)
def predict(e, w_deg):
    w = np.radians(w_deg); ft, fs = np.pi / 2 - w, 3 * np.pi / 2 - w
    ph = ((M_of(fs, e) - M_of(ft, e)) / (2 * np.pi)) % 1
    ratio = (1 + e * np.sin(w)) / (1 - e * np.sin(w))
    return ph, ratio
TOL = 0.01   # phase tolerance used for "agrees" (Gaia's own errors are far larger than TESS's 0.0003)
out = dict(observed=dict(phase_gap=obs_phase, phase_gap_err=obs_phase_err, duration_ratio=obs_ratio, duration_ratio_err=obs_ratio_err,
                         primary_h=tm['primary']['total_h'], secondary_h=tm['secondary']['total_h']), tol_phase=TOL)
print('observed', out['observed'])
n = 20000
for _, r in nss.iterrows():
    key = r.solution_type
    for flip in (0, 180):
        e = np.clip(rng.normal(r.eccentricity, r.eccentricity_error, n), 0, 0.95)
        w = rng.normal(r.arg_periastron, r.arg_periastron_error, n) + flip
        ph, ratio = predict(e, w)
        p0, ra0 = predict(r.eccentricity, r.arg_periastron + flip)
        d = (ph - obs_phase + 0.5) % 1 - 0.5
        res = dict(e=r.eccentricity, e_err=r.eccentricity_error, w=r.arg_periastron, w_err=r.arg_periastron_error, flip_deg=flip,
                   point_phase=float(p0), point_ratio=float(ra0),
                   phase_p16_50_84=[float(x) for x in np.percentile(ph, [16, 50, 84])],
                   frac_within_tol=float(np.mean(np.abs(d) < TOL)),
                   ratio_p16_50_84=[float(x) for x in np.percentile(ratio, [16, 50, 84])])
        out[f'{key}_w+{flip}'] = res; print(key, flip, res)
# control: flat prior
e = rng.uniform(0, 0.9, 200000); w = rng.uniform(0, 360, 200000); ph, ratio = predict(e, w)
d = (ph - obs_phase + 0.5) % 1 - 0.5
out['control_flat_prior'] = dict(frac_phase_within_tol=float(np.mean(np.abs(d) < TOL)),
    frac_phase_and_ratio=float(np.mean((np.abs(d) < TOL) & (np.abs(ratio - obs_ratio) < 0.1))), n=200000)
print('control', out['control_flat_prior'])
json.dump(out, open('data/gaia_vs_eclipses_165428213.json', 'w'), indent=1)
