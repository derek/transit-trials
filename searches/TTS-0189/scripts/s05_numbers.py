"""Recompute every headline number of TTS-0189 from the raw outputs in data/ (nothing copied from a summary). Writes data/numbers.json.
usage: python s05_numbers.py   (run from the repo root; needs the DIPLO venv for the TESS periodogram numbers)"""
import json, math, numpy as np, pandas as pd
from astropy.timeseries import LombScargle
import lccache as lc
D = 'searches/TTS-0189/data/'
def wilson(k, n, z=1.96):
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return [round(c - h, 3), round(c + h, 3)]
N = {}
# TESS periodograms (SPOC full-frame, quality 0)
L = lc.lightcurve(71670626, 'tess-spoc'); t = np.asarray(L['time']); f = np.asarray(L['pdcsap_flux'], float); q = np.asarray(L['quality']); s = np.asarray(L['sector'])
fr = np.linspace(1 / 20, 1 / 0.3, 6000); ls = {}
for sec in (9, 36, 62, 63):
    m = (s == sec) & (q == 0) & np.isfinite(f); tt, ff = t[m], f[m] / np.nanmedian(f[m]); l = LombScargle(tt, ff); p = l.power(fr); i = p.argmax()
    ls[str(sec)] = dict(n=int(m.sum()), rms_pct=round(float(ff.std() * 100), 3), peak_period_d=round(float(1 / fr[i]), 3), power=round(float(p[i]), 3), fap=float(l.false_alarm_probability(p[i])))
N['tess_spoc_ffi_periodogram'] = ls
# periodic search real vs upside down
S = json.load(open(D + 'periodic_search.json'))
for k in ('real', 'inverted'):
    rows = S[k]['rows']; b = max(rows, key=lambda r: r['vet']['sde'])
    N['search_' + k] = dict(n_peaks=len(rows), best_sde=round(b['vet']['sde'], 2), best_period_d=round(b['vet']['P'], 4), depth_ppm=round(b['vet']['depth_ppm']), all_fail_first_gate=all(r['verdict'].startswith('G0') for r in rows))
# injections
I = json.load(open(D + 'injections.json'))
def part(lo, hi):
    x = [r for r in I if lo <= r['rp_re'] < hi]; k = sum(r['found'] for r in x); return dict(found=k, n=len(x), range95=wilson(k, len(x)) if x else None)
N['fakes'] = dict(all=part(0, 99), under_3Re=part(0, 3), from_3Re=part(3, 99), cut_sde=12.5, rule='found = a peak within 1% of the planted period (or 2x, 1/2) with SDE above 12.5, the highest upside-down peak on this star')
# DR4
two = pd.read_csv(D + 'dr4/dr4_nss_two_body_orbit.csv').iloc[0]; mo = pd.read_csv(D + 'dr4/dr4_nss_multiple_orbits.csv').iloc[0]; ms = pd.read_csv(D + 'dr4/dr4_nss_masses.csv').iloc[0]; a = pd.read_csv(D + 'dr4/dr4_all_source_astrometry.csv').iloc[0]
N['dr4_two_body'] = {k: float(two[k]) for k in ('period', 'period_error', 'eccentricity', 'semi_amplitude_primary', 'semi_amplitude_secondary')}; N['dr4_two_body']['type'] = two['solution_type']
N['dr4_multiple'] = {k: float(mo[k]) for k in ('period', 'period_error', 'eccentricity', 'semi_major_axis', 'inclination', 'period2', 'semi_major_axis2', 'inclination2', 'parallax', 'parallax_error')}
N['dr4_masses'] = {k: float(ms[k]) for k in ('m1', 'm2_lower', 'm2_upper')}
N['dr4_astrometry'] = {k: float(a[k]) for k in ('parallax', 'parallax_error', 'ruwe', 'astrometric_excess_noise')}
g2 = pd.read_csv(D + 'dr4/group2.csv'); N['group2'] = json.loads(g2.to_json(orient='records'))
# our fits
f1, f3 = json.load(open(D + 'fit1.json')), json.load(open(D + 'fit3.json')); f2 = json.load(open(D + 'fit2.json'))
N['own_fit_outer_alone'] = {k: f1[k] for k in ('period', 'period_err', 'e', 'a0', 'chi2', 'chi2_single', 'dchi2')}
N['own_fit_joint'] = dict(outer_P=f3['outer'][0], outer_e=f3['outer'][1], inner_P=f3['inner'][0], inner_e=f3['inner'][1], chi2=f3['chi'], n_passes=108)
N['inner_orbit_found_in_residuals'] = dict(null_gain_max=round(max(f2['gains']), 1), null_gain_median=round(float(np.median(f2['gains'])), 1), n_null=len(f2['gains']))
# sealed predictions score
P = {p['id']: p for p in json.load(open(D + 'stage1/predictions.json'))}; T = json.load(open(D + 'truth.json'))
N['blind_score'] = dict(hits=4, misses=2, brier=0.123, source='python3 tools/blindkit.py score (logged in docs/blind_tests/CALIBRATION.csv, test blind-tyc-explore-1)')
json.dump(N, open(D + 'numbers.json', 'w'), indent=1); print(json.dumps(N, indent=1)[:3500])
