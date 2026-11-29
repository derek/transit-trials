"""Numbers for the survivors' case pages and their written Gaia DR4 predictions (made 29 Nov 2026, before the
DR4 release on 2 Dec 2026). Writes data/survivors.json. Every number is recomputed from data/timing/*.npz,
data/gaia_orbits.csv and data/pixels/; nothing is typed in.

Per survivor:
 - eclipse ephemeris (period, time of a main eclipse, BTJD) from the Gaia-delay fit (s02 gaia_fit);
 - c fitted separately to the deeper and to the shallower eclipses (a third star moves both the same way);
 - the share of time spent in eclipse (two eclipses, full width), i.e. roughly the share of Gaia's looks that
   should catch an eclipse;
 - the DR3 orbit numbers the DR4 predictions are tested against."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import s02_timing as T, orbit
D = os.path.join(HERE, '..', 'data')
R = pd.read_csv(os.path.join(D, 'results.csv'))
O = pd.read_csv(os.path.join(D, 'gaia_orbits.csv'))
out = {}
for r in R[R.cls.str.startswith('triple')].itertuples():
    tic = int(r.tic)
    tm = json.load(open(os.path.join(D, 'timing', f'{tic}.json')))
    z = np.load(os.path.join(D, 'timing', f'{tic}.npz'))
    ecl = [dict(k=z[f'{n}_k'], T=z[f'{n}_T'], sT=z[f'{n}_sT']) for n in ('main', 'second') if f'{n}_T' in z.files]
    preds = T.gaia_pred(int(r.source_id)); pr = preds[0]
    g, (TT, r0, r1, sec) = T.gaia_fit(ecl, pr, r.P_true)
    # ephemeris: refit to get the zero point and period (cycle numbers from etv2 are relative to its own epoch)
    k = np.concatenate([e['k'] for e in ecl[:1]]); Tm = ecl[0]['T']; sTm = ecl[0]['sT']
    dA = orbit.delay(Tm, pr) / 86400
    X = np.column_stack([np.ones_like(k), k, dA]); w = 1 / sTm
    cc, *_ = np.linalg.lstsq(X * w[:, None], Tm * w, rcond=None)
    sep = {}
    for i, e in enumerate(ecl):
        gi, _ = T.gaia_fit([e], pr, r.P_true)
        sep[('main', 'second')[i]] = dict(c=gi['c'], c_err=gi['c_err'], n=gi['n'])
    dur_d = tm['dur_h'] / 24
    n_ecl = 2 if len(ecl) > 1 else 1
    oo = O[O.source_id == r.source_id]
    out[tic] = dict(
        source_id=int(r.source_id), P_true=float(cc[1]), T0_main_btjd=float(cc[0]), ephemeris_note='T0 + n*P, plus c x the Gaia-orbit delay (scripts/orbit.py)',
        depth_main=r.depth_main, depth_second=r.depth_second if n_ecl > 1 else None, second_phase=r.second_phase,
        dur_h=tm['dur_h'], eclipse_time_fraction=float(min(1, n_ecl * dur_d / cc[1])),
        c=g['c'], c_err=g['c_err'], c_by_eclipse=sep, predicted_swing_ptp_min=g['predicted_ptp_min'], fitted_swing_ptp_min=float(abs(g['c']) * g['predicted_ptp_min']),
        rms_line_min=g['rms_line_min'], rms_gaia_min=g['rms_gaia_min'], n_eclipses=g['n'], sectors_timed=int(r.sectors_timed),
        gaia_dr3=[{k: (None if pd.isna(v) else (float(v) if isinstance(v, (int, float, np.floating, np.integer)) and k != 'source_id' else v))
                   for k, v in row.items() if k in ('nss_solution_type', 'period', 'period_error', 'eccentricity', 'eccentricity_error',
                                                    't_periastron', 'semi_amplitude_primary', 'inclination', 'parallax', 'significance')}
                  for _, row in oo.iterrows()],
        used_solution=pr['type'], sign_known=pr['sign_known'], A_s=pr['A_s'])
    print(tic, json.dumps(out[tic], default=str)[:900])
json.dump(out, open(os.path.join(D, 'survivors.json'), 'w'), indent=1, default=str)
