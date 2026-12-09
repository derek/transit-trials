"""TTS-0293 step 5: does the orbit fitted to Gaia's positions (no velocities used) predict the velocity curve?
For each astrometric fit (period fixed on a grid, e, periastron time and orientation from the positions only), fit the velocities with
that orbit's period, e and periastron time fixed; only gamma, K cos w, K sin w (3 numbers) are fitted to the velocities.
Null: the same but with the periastron time moved to a random phase (20000 draws; period and e kept). p = share of random phases fitting as well.
Also compares K and w with what the positions predict (K = 2 pi a0 sin i /(P sqrt(1-e^2)), photocentre taken as the visible star's orbit;
the velocity w is the visible star's, the position w has the usual 180-degree ambiguity)."""
import numpy as np, csv, json
import mo
from kep import *
rng = np.random.default_rng(2937)
d = dict(np.load('data/passes_T.npz')); tr = float(np.mean(d['t']))
rows = [r for r in csv.DictReader(open('../TTS-0290/data/rv/1937497512876953472.csv')) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan', '')]
t = np.array([float(r['obs_time_rv']) for r in rows]); y = np.array([float(r['radial_velocity']) for r in rows]); e_ = np.array([float(r['radial_velocity_error']) for r in rows])
o = np.argsort(t); t, y, e_ = t[o], y[o], e_[o]; w = 1 / e_ ** 2
c_const = float((w * (y - (w * y).sum() / w.sum()) ** 2).sum())
plx = 28.63; out = {'chi2_constant': round(c_const, 1), 'n': len(t), 'rows': []}
for P0 in (1786.3, 1913.5, 2200, 2434.6, 2793.8):
    chi, e, tp, b = mo.fit_fixedP(d, P0, tr); a0, inc, node, om = mo.elements(*b[5:9]); Tp = tr + tp
    beta, fit, c = fit_lin(t, y, w, P0, e, Tp)
    K = float(np.hypot(beta[1], beta[2])); wv = float(np.degrees(np.arctan2(beta[2], beta[1])) % 360)
    Kpred = 4.74047 * 2 * np.pi * (a0 / plx) * np.sin(np.radians(inc)) / ((P0 / 365.25) * np.sqrt(1 - e ** 2))
    cs = np.array([fit_lin(t, y, w, P0, e, tp_)[2] for tp_ in rng.uniform(0, P0, 20000)])
    out['rows'].append(dict(P=P0, e=round(e, 3), chi2_from_position_orbit=round(c, 1), p_random_phase=round((1 + (cs <= c).sum()) / 20001, 5), K_rv=round(K, 2), K_pred=round(float(Kpred), 2),
                            w_rv=round(wv, 0), w_pos=round(float(om) % 360, 0), w_pos_plus180=round((float(om) + 180) % 360, 0), a0_mas=round(float(a0), 1), inc=round(float(inc), 1)))
    print(out['rows'][-1])
json.dump(out, open('data/orbit_crosscheck.json', 'w'), indent=1)
