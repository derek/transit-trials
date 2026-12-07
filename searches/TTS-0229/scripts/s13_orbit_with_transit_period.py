"""With the period fixed by the two dips (TESS 2021 and Gaia's own brightness dip in 2017), map how well every orbit shape
(eccentricity e, time of closest approach tp) fits Gaia's per-pass positions, and ask: among the orbits that put a crossing
(conjunction) at the TESS dip, how good is the best one, what tilt and shape does it have, and how long would the crossing
last? The same question is asked for 150 made-up dip times spread over the orbit (decoys), to see how special the real time is.
   python s13_orbit_with_transit_period.py epochs.parquet P DIP_BTJD R_STAR M_STAR out.json"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G, wobble_gates as W
from s10_orbit_fit import load, J2010_BTJD
D = load(sys.argv[1]); P, DIP, RS, MS = (float(x) for x in sys.argv[2:6])
t_ref = float(np.mean(D['t'])); n = len(D['t'])
es = np.arange(0.0, 0.975, 0.01); tps = np.arange(0.0, P, 0.2)
rows = []
for e in es:
    for tp in (tps if e > 0 else [0.0]):
        chi2, beta = G.lin_fit(D, P, e, tp, t_ref)
        a0, inc, w, _ = W.campbell(*beta[5:9])
        for name, nu in (('A', np.pi / 2 - w), ('B', 3 * np.pi / 2 - w)):
            E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
            t = t_ref + tp + (E - e * np.sin(E)) / (2 * np.pi) * P + J2010_BTJD
            rows.append((e, tp, chi2, name == 'A', ((t - DIP + P / 2) % P) - P / 2, np.degrees(inc), a0, beta[4], (1 - e * e) / (1 + e * np.cos(nu)), nu))
R = np.array(rows, float); chi_min = R[:, 2].min(); red = chi_min / (n - 11)        # 11 = 5 single-star + 4 orbit size/orientation + e, tp
best = R[R[:, 2].argmin()]
arel_rs = lambda m2: ((MS + m2) * (P / 365.25) ** 2) ** (1 / 3) * 215.032 / RS      # relative orbit size in star radii


def at(offset, tol=0.25):
    """Best orbit with a conjunction within tol days of DIP + offset."""
    x = R[np.abs(((R[:, 4] - offset + P / 2) % P) - P / 2) < tol]
    return x[x[:, 2].argmin()] if len(x) else None


def describe(b):
    e, tp, chi2, isA, off, inc, a0, plx, rfac, nu = b
    q_over = a0 / plx / (((MS) * (P / 365.25) ** 2) ** (1 / 3))                       # photocentre orbit / relative orbit ~ m2/(m1+m2) for a dark companion
    m2 = MS * q_over / (1 - q_over); aR = arel_rs(m2)
    bimp = aR * rfac * abs(np.cos(np.radians(inc)))
    vfac = np.sqrt(max(1 + e * e + 2 * e * np.cos(nu), 0) / (1 - e * e))             # sky-plane speed at conjunction / circular speed (edge-on)
    t14_central_h = P * 24 / np.pi * 1.097 / aR / vfac
    return dict(e=float(e), chi2=float(chi2), dchi2_vs_best=float(chi2 - chi_min), dchi2_scaled=float((chi2 - chi_min) / red), conj='A' if isA else 'B', incl_deg=float(inc),
                a0_mas=float(a0), m2_mjup=float(m2 * W.MJ_PER_MSUN), impact_b_at_nominal_tilt=float(bimp), tilt_range_that_transits_deg=float(np.degrees(np.arcsin(min(1, 1.097 / (aR * rfac))))),
                t14_central_h=float(t14_central_h))


out = dict(P=P, n_pass=n, chi2_best=float(chi_min), chi2_per_dof=float(red), best=describe(best), best_conj_offset_d=float(best[4]),
           circular=describe(R[0]), circular_conj_offsets_d=[float(R[0][4]), float(R[1][4])], at_dip=describe(at(0.0)))
dec = np.linspace(-P / 2, P / 2, 150, endpoint=False) + 0.01
dch = np.array([at(o)[2] - chi_min if at(o) is not None else np.nan for o in dec]) / red
out['decoys'] = dict(n=int(np.isfinite(dch).sum()), share_fitting_as_well_as_dip=float(np.nanmean(dch <= out['at_dip']['dchi2_scaled'])),
                     median_dchi2_scaled=float(np.nanmedian(dch)), offsets_d=dec.round(2).tolist(), dchi2_scaled=np.round(dch, 2).tolist())
# orbits with a conjunction at the dip AND a crossing speed that gives the measured 4.2 h for a central crossing (speed 1.9 to 2.3 x circular)
vf = np.sqrt(np.clip(1 + R[:, 0] ** 2 + 2 * R[:, 0] * np.cos(R[:, 9]), 0, None) / (1 - R[:, 0] ** 2))
both = R[(np.abs(R[:, 4]) < 0.5) & (vf > 1.9) & (vf < 2.3)]
out['at_dip_with_measured_duration'] = describe(both[both[:, 2].argmin()]) if len(both) else None
ok = R[(R[:, 2] - chi_min) / red < 4.0]
out['within_dchi2_4'] = dict(e_range=[float(ok[:, 0].min()), float(ok[:, 0].max())], incl_range=[float(ok[:, 5].min()), float(ok[:, 5].max())],
                             conj_offsets_d=[float(ok[:, 4].min()), float(ok[:, 4].max())])
json.dump(out, open(sys.argv[6], 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'decoys'}, indent=1)); print({k: v for k, v in out['decoys'].items() if k not in ('offsets_d', 'dchi2_scaled')})
print('decoy dchi2 every 6th:', list(zip(dec.round(0)[::6], np.round(dch, 1)[::6])))
