"""TTS-0293 step 7: is the red dwarf bound to HD 220821 once both stars' own orbital motion is allowed for?
Inputs (all in data/): Gaia DR4 rows (dr4_rows.json), our own refits (proper motion of the red dwarf with its orbit fitted, at each candidate period),
Gaia's resolved pair solution for HD 220821 (its 0.46 arcsec companion: relative proper motion pmra_diff, pmdec_diff, taken as secondary minus primary;
the other sign is run as a sensitivity case) and the RVs. Monte Carlo 200000 draws. Quantities:
 - dv_tan(red dwarf pm from the refit at P in {1786,1913,2200,2435,2794} d) vs HD 220821 barycentre pm = primary pm + s*f*pm_diff, f=U(0.30,0.45) (companion share of the pair's mass), s=+1 or -1;
 - dv_rv = gamma(red dwarf, Keplerian fit at the same P) - RV(HD 220821 Gaia mean) with HD 220821's own reflex velocity along the line of sight unknown: U(-f*v_rel, +f*v_rel), v_rel=10 km/s (44 yr orbit, 16 AU);
 - mass: HD 220821 pair 1.74 (1.6-1.9) + red dwarf 0.4-0.6 + its hidden companions 0-0.4 -> U(2.0, 2.9) Msun; r3D = projected x U(1,1.5).
Reports the share of draws with v3D < v_escape, plus the sideways-only share."""
import json, numpy as np, csv, sys
sys.path.insert(0, 'scripts'); import mo
from kep import fit_lin
rng = np.random.default_rng(2938)
rows = json.load(open('data/dr4_rows.json')); gs = {r['source_id']: r for r in rows['gaia_source']}; rp = rows['nss_resolved_pair'][0]
T, O = '1937497512876953472', '1937497444158985344'; KMS = 4.740470; G_AU = 29.7847
plx = 28.4; r_au = 57.4 * 1000 / plx
d = dict(np.load('data/passes_T.npz')); tr = float(np.mean(d['t']))
rv = [r for r in csv.DictReader(open('../TTS-0290/data/rv/' + T + '.csv')) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan', '')]
t = np.array([float(r['obs_time_rv']) for r in rv]); y = np.array([float(r['radial_velocity']) for r in rv]); e_ = np.array([float(r['radial_velocity_error']) for r in rv]); o = np.argsort(t); t, y, e_ = t[o], y[o], e_[o]; w = 1 / e_ ** 2
pm_o = np.array([float(rp['pmra_primary']), float(rp['pmdec_primary'])]); diff = np.array([float(rp['pmra_diff']), float(rp['pmdec_diff'])])
rv_o = float(gs[O]['radial_velocity']); N = 200000; res = {}; rows_out = []
for P0 in (1786.3, 1913.5, 2200, 2434.6, 2793.8):
    chi, e, tp, b = mo.fit_fixedP(d, P0, tr); pm_t = np.array([b[2], b[3]]) * 365.25
    gam = fit_lin(t, y, w, P0, e, tr + tp)[0][0]
    for s in (+1, -1):
        f = rng.uniform(.30, .45, N); pm_b = pm_o[None, :] + s * f[:, None] * diff[None, :]
        dvt = KMS * np.hypot(*(pm_t[None, :] - pm_b).T + rng.normal(0, 0.25, (2, N))) / plx   # 0.25 mas/yr: refit pm uncertainty (Gaia quoted 0.2)
        dvr = gam - rv_o + rng.uniform(-1, 1, N) * f * 10.0 + rng.normal(0, 0.5, N)
        M = rng.uniform(2.0, 2.9, N); vesc = G_AU * np.sqrt(2 * M / (r_au * rng.uniform(1, 1.5, N)))
        v3 = np.hypot(dvt, dvr); r = dict(P=P0, sign=s, dv_tan_median=round(float(np.median(dvt)), 2), dv_rv_abs_median=round(float(np.median(np.abs(dvr))), 2), vesc_median=round(float(np.median(vesc)), 2),
                                         share_sideways_below_escape=round(float((dvt < vesc).mean()), 2), share_3d_below_escape=round(float((v3 < vesc).mean()), 2))
        rows_out.append(r); print(r)
# the plain numbers
base = {'dv_tan_catalogue_kms': round(KMS * float(np.hypot(float(gs[T]['pmra']) - float(gs[O]['pmra']), float(gs[T]['pmdec']) - float(gs[O]['pmdec']))) / plx, 2),
        'pair_relative_speed_AaAb_kms': round(KMS * float(np.hypot(*diff)) / plx, 2), 'projected_AU': round(r_au), 'separation_AaAb_AU': float(rp['separation_au'])}
json.dump(dict(base=base, rows=rows_out), open('data/bound.json', 'w'), indent=1); print(base)
