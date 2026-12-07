"""Fit an orbit, from scratch, to Gaia DR4's per-pass positions of one star and ask when the companion would cross the star's
disc. Astrometry cannot tell which side of the orbit is nearer to us, so each orbit has two possible crossing times per turn
(conjunctions A and B); both are reported. Errors: bootstrap over Gaia passes (each resample refit).
   python s10_orbit_fit.py epochs.parquet DIP_BTJD out.json [n_boot]"""
import sys, os, json, numpy as np, pyarrow.parquet as pq
from scipy.optimize import minimize
from multiprocessing import Pool
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G, wobble_gates as W
J2010_BTJD = 2455197.5 - 2457000.0


def load(path):
    rows = []
    for r in pq.read_table(path).to_pylist():
        r = {k: (np.array(v, float) if isinstance(v, list) and k != 'used_by_agis_al' else v) for k, v in r.items()}
        u = np.asarray(r['used_by_agis_al'], bool)
        for k in ('scan_pos_angle', 'parallax_factor_al'):
            v = np.atleast_1d(np.asarray(r[k], float))
            r[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
        r['agis_source_excess_noise'] = 0.0          # CCD errors only (TTS-0181: with the excess noise chi2 is far too loose)
        rows.append(r)
    return G.transits_from_epoch_astrometry(rows)


def conj(P, e, tp, beta, t_ref, near):
    """BTJD of conjunctions A and B nearest to `near`, plus inclination (deg) and a0 (mas)."""
    a0, inc, w, _ = W.campbell(*beta[5:9]); out = []
    for nu in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
        t = t_ref + tp + (E - e * np.sin(E)) / (2 * np.pi) * P + J2010_BTJD
        out.append(t + np.round((near - t) / P) * P)
    return out, float(np.degrees(inc)), float(a0)


def fit(d, x0, circ=False):
    t_ref = float(np.mean(d['t']))
    if circ:
        f = lambda x: G.lin_fit(d, np.exp(x[0]), 0.0, 0.0, t_ref)[0]
        r = minimize(f, [x0[0]], method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-7))
        P, e, tp = float(np.exp(r.x[0])), 0.0, 0.0
    else:
        r = minimize(G._chi2_nl, x0, args=(d, t_ref), method='Nelder-Mead', options=dict(xatol=1e-7, fatol=1e-6, maxiter=3000))
        P, e, ph = G._unpack(r.x); tp = ph * P / (2 * np.pi)
    chi2, beta = G.lin_fit(d, P, e, tp, t_ref)
    return dict(P=float(P), e=float(e), tp=float(tp), chi2=float(chi2), beta=beta, t_ref=t_ref)


def boot(a):
    seed, circ = a
    r = np.random.default_rng(seed); n = len(D['t']); idx = np.sort(r.integers(0, n, n))
    d = {k: v[idx] for k, v in D.items()}
    f = fit(d, X0, circ); (ta, tb), inc, a0 = conj(f['P'], f['e'], f['tp'], f['beta'], f['t_ref'], DIP)
    return [f['P'], f['e'], inc, a0, ta, tb]


if __name__ == '__main__':
    D = load(sys.argv[1]); DIP = float(sys.argv[2]); nb = int(sys.argv[4]) if len(sys.argv) > 4 else 300
    t_ref = float(np.mean(D['t'])); chi0 = G.lin_fit(D, None, t_ref=t_ref)[0]
    b = G.fit_orbit(D, n_starts=20, seed=1)
    out = dict(n_pass=int(len(D['t'])), span_d=float(np.ptp(D['t'])), chi2_single_star=chi0, scratch_fit={k: v for k, v in b.items()})
    pct = lambda x: [float(np.percentile(x, q)) for q in (2.5, 16, 50, 84, 97.5)]
    for name, circ in (('free_e', False), ('circular', True)):
        best = None
        for e0 in (-3.0, -1.0, 0.5):
            for ph in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                f = fit(D, [np.log(b['period']), e0, ph], circ)
                if best is None or f['chi2'] < best['chi2']: best = f
                if circ: break
            if circ: break
        (ta, tb), inc, a0 = conj(best['P'], best['e'], best['tp'], best['beta'], best['t_ref'], DIP)
        X0 = [np.log(best['P']), np.log(max(best['e'], 1e-3) / (0.98 - max(best['e'], 1e-3))), 2 * np.pi * best['tp'] / best['P']]
        with Pool(4, initializer=lambda: None) as p:
            B = np.array(p.map(boot, [(s, circ) for s in range(1000, 1000 + nb)]))
        wrap = lambda x, c: (x - c + best['P'] / 2) % best['P'] - best['P'] / 2          # offset from the best-fit time, within one turn
        out[name] = dict(P=best['P'], e=best['e'], chi2=best['chi2'], dof=int(len(D['t']) - (12 if not circ else 10)), incl_deg=inc, a0_mas=a0,
                         plx=float(best['beta'][4]), conj_A_btjd=float(ta), conj_B_btjd=float(tb), dip_minus_A_d=float(wrap(DIP, ta)), dip_minus_B_d=float(wrap(DIP, tb)),
                         boot_n=len(B), boot_P=pct(B[:, 0]), boot_e=pct(B[:, 1]), boot_incl=pct(B[:, 2]), boot_a0=pct(B[:, 3]),
                         boot_conjA_offset_d=pct(wrap(B[:, 4], ta)), boot_conjB_offset_d=pct(wrap(B[:, 5], tb)),
                         frac_boot_A_within_3d_of_dip=float(np.mean(np.abs(wrap(B[:, 4], DIP)) < 3)), frac_boot_B_within_3d_of_dip=float(np.mean(np.abs(wrap(B[:, 5], DIP)) < 3)))
        print(name, json.dumps(out[name], indent=1))
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
