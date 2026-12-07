"""C-0010: the (e, w) that the eclipse timing itself implies (phase gap and duration ratio from s01/s02), by grid search,
and its distance from each Gaia solution in Gaia's own error units. Errors: observed phase gap and ratio perturbed by their
errors (3,000 draws), best grid point each time. Uses predict() from s02 (copied here)."""
import json, numpy as np
exec(open('scripts/s02_compare.py').read().split('TOL = ')[0].split("rng = ")[0])   # imports
def M_of(f, e):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2)); return (E - e * np.sin(E)) % (2 * np.pi)
def predict(e, w_deg):
    w = np.radians(w_deg); ft, fs = np.pi / 2 - w, 3 * np.pi / 2 - w
    return ((M_of(fs, e) - M_of(ft, e)) / (2 * np.pi)) % 1, (1 + e * np.sin(w)) / (1 - e * np.sin(w))
g = json.load(open('data/gaia_vs_eclipses_165428213.json')); o = g['observed']
E_, W_ = np.meshgrid(np.linspace(0.0, 0.9, 451), np.linspace(0, 360, 721)); PH, RA = predict(E_, W_)
# duration ratio ignores impact parameter: give it a 10% extra systematic error
rs = np.hypot(o['duration_ratio_err'] / o['duration_ratio'], 0.10)
def best(phase, ratio):
    chi = (((PH - phase + 0.5) % 1 - 0.5) / o['phase_gap_err']) ** 2 + (np.log(RA / ratio) / rs) ** 2
    i = np.unravel_index(np.argmin(chi), chi.shape); return E_[i], W_[i], chi[i]
rng = np.random.default_rng(3); b = [best(rng.normal(o['phase_gap'], o['phase_gap_err']), o['duration_ratio'] * np.exp(rng.normal(0, rs))) for _ in range(1500)]
b = np.array(b); e0, w0, c0 = best(o['phase_gap'], o['duration_ratio'])
res = dict(e_eclipse=float(e0), w_eclipse=float(w0), chi2_min=float(c0), e_p16_50_84=[float(x) for x in np.percentile(b[:, 0], [16, 50, 84])],
           w_p16_50_84=[float(x) for x in np.percentile(b[:, 1], [16, 50, 84])], duration_ratio_systematic=0.10)
nss = g
for name, e, ee, w, we in [('SB1', 0.5340271802785965, 0.04744863, 239.3296975562868, 5.9256997), ('Orbital', 0.1661564671047466, 0.27657092, 278.89007321945604, 70.47773)]:
    res['e_distance_sigma_' + name] = float(abs(res['e_eclipse'] - e) / ee); res['w_distance_sigma_' + name] = float(abs(((res['w_eclipse'] - w + 180) % 360) - 180) / we)
print(json.dumps(res, indent=1)); json.dump(res, open('data/eclipse_implied_orbit_165428213.json', 'w'), indent=1)
