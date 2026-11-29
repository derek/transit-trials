"""Derived quantities and forecasts from a fitted parameter vector (dyn.py NAMES order)."""
import os
import sys, json, numpy as np, pandas as pd, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dyn import *
GOST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../docs/gaia_dr4_n6_windows/gost_2026-11-28.csv')
PLX = 1.482     # mas, Gaia DR3 acceleration solution (1.482 +- 0.016)
DR3 = (1690.43 - 2457000 + 2457000, None)
DR3_SPAN = (2456863.94 - 2457000, 2457901.0 - 2457000)       # 25 Jul 2014 - 28 May 2017 (BTJD)
DR4_SPAN = (2456863.94 - 2457000, 2458869.42 - 2457000)       # 25 Jul 2014 - 20 Jan 2020 (BTJD)
AU_KMS = 1731.456837

def gost_times():
    g = pd.read_csv(GOST, skipinitialspace=True); g = g[g['Target'] == 'TTC-0004']
    return np.sort(g['ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]'].values - 2457000 - 18.6 / 86400)

def track(p, times, m1=None, m2=None, dt=0.05):
    """photocentre (= F star, >99% of the light) position on the sky relative to the barycentre (AU),
    pair-COM line-of-sight velocity (km/s), F-star velocity (km/s), and inner osculating elements."""
    times = np.sort(np.asarray(times)); sim, d, m1, m2 = build(p, m1, m2, dt)
    i0 = np.searchsorted(times, TREF); s2 = sim.copy()
    out = np.zeros((len(times), 12))
    def grab(s, j):
        a, b, c = s.particles[0], s.particles[1], s.particles[2]
        o = b.orbit(primary=a)
        mt = a.m + b.m
        out[j] = (a.x, a.y, (a.m * a.vz + b.m * b.vz) / mt * AU_KMS, a.vz * AU_KMS, o.e, o.omega, o.inc, o.Omega, o.P, c.x, c.y, 0)
    for j in range(i0, len(times)): sim.integrate(times[j]); grab(sim, j)
    for j in range(i0 - 1, -1, -1): s2.integrate(times[j]); grab(s2, j)
    return times, out

def mutual_inclination(p):
    sim, d, m1, m2 = build(p)
    o1 = sim.particles[1].orbit(primary=sim.particles[0]); o2 = sim.particles[2].orbit(primary=sim.com(last=2))
    h1 = np.array([np.sin(o1.inc) * np.sin(o1.Omega), -np.sin(o1.inc) * np.cos(o1.Omega), np.cos(o1.inc)])
    h2 = np.array([np.sin(o2.inc) * np.sin(o2.Omega), -np.sin(o2.inc) * np.cos(o2.Omega), np.cos(o2.inc)])
    return float(np.degrees(np.arccos(np.clip(h1 @ h2, -1, 1)))), o2

def poly_fit_gaia(t, x, y):
    """least-squares 2-D cubic (Gaia 'Acceleration9': position, proper motion, acceleration, jerk) in years from 2016.0."""
    tau = (t - (2457389.0 - 2457000)) / 365.25
    A = np.vstack([np.ones_like(tau), tau, 0.5 * tau ** 2, tau ** 3 / 6]).T
    cx = np.linalg.lstsq(A, x, rcond=None)[0]; cy = np.linalg.lstsq(A, y, rcond=None)[0]
    acc = np.hypot(cx[2], cy[2]); jerk = np.hypot(cx[3], cy[3])
    ang = np.degrees(np.arctan2(cx[2] * cy[3] - cy[2] * cx[3], cx[2] * cx[3] + cy[2] * cy[3]))
    return dict(acc=float(acc), jerk=float(jerk), angle=float(ang))

def gaia_dr3_observed():
    ax, ay, jx, jy = -0.7309971712146076, -0.6582243384622742, 2.5523644620260195, -3.946910570872628   # ra, dec (mas/yr^2, mas/yr^3)
    return dict(acc=float(np.hypot(ax, ay)), jerk=float(np.hypot(jx, jy)),
                angle=float(np.degrees(np.arctan2(ax * jy - ay * jx, ax * jx + ay * jy))))

def summary(p, m1=M1, m2=M2):
    d = dict(zip(NAMES, p)); e2 = d['h2'] ** 2 + d['k2'] ** 2
    phi, o2 = mutual_inclination(p)
    mt = m1 + m2 + d['m3']
    a2 = (G * mt * (d['P2'] / 2 / np.pi) ** 2) ** (1 / 3); a12 = a2 * d['m3'] / mt
    tg = gost_times(); tg3 = tg[tg < DR3_SPAN[1]]
    t, o = track(p, tg3, m1, m2)
    mod = poly_fit_gaia(t, o[:, 0] * PLX, o[:, 1] * PLX)     # AU * mas = mas (parallax in mas = mas per AU)
    tt = np.linspace(-2600, 4400, 1400); t2, o2t = track(p, tt, m1, m2)
    triaud = (tt > 2454466 - 2457000) & (tt < 2457754 - 2457000)
    gaia_rv = (tt > DR3_SPAN[0]) & (tt < DR3_SPAN[1])
    tess = (tt > 1325) & (tt < 4060)
    def ew(mask):   # RV convention (z away from us): the F star orbit omega equals the rebound relative-orbit omega (z toward us); both put the main eclipse at nu+omega=90 deg
        return dict(e_mean=float(np.mean(o2t[mask, 4])), e_min=float(np.min(o2t[mask, 4])), e_max=float(np.max(o2t[mask, 4])),
                    omega_star_deg=float(np.degrees(np.angle(np.mean(np.exp(1j * o2t[mask, 5])))) % 360))
    vcom = o2t[:, 2]
    return dict(P2=d['P2'], e2=e2, m3=d['m3'], a2_AU=float(a2), a12_AU=float(a12), mutual_incl_deg=phi, i2_sky_deg=float(np.degrees(o2.inc)),
                phot_semimajor_mas=float(a12 * PLX), K_outer_kms=float((vcom.max() - vcom.min()) / 2),
                ltte_semiamp_min=float(a12 * np.sin(o2.inc) * 499.005 / 60 * np.sqrt(1 - e2 ** 2 * np.cos(o2.omega) ** 2)),
                stability=float(stability(p, m1, m2)), inner_triaud_window=ew(triaud), inner_gaia_dr3_window=ew(gaia_rv), inner_tess=ew(tess),
                inner_inc_2018=float(np.degrees(np.interp(1400, tt, o2t[:, 6]))), inner_inc_2025=float(np.degrees(np.interp(3900, tt, o2t[:, 6]))),
                gaia_dr3_model=mod, gaia_dr3_observed=gaia_dr3_observed())

def mean_period(p, t_lo, t_hi):
    """mean eclipse spacing in [t_lo, t_hi] from the model's predicted eclipse times (linear fit)."""
    d = dict(zip(NAMES, p)); k = np.arange(np.floor((t_lo - d['Tc1']) / d['P1']), np.ceil((t_hi - d['Tc1']) / d['P1']) + 1).astype(int)
    t, b = predict(p, k, dt=0.05)
    if t is None: return None
    return float(np.polyfit(k, t, 1)[0])

if __name__ == '__main__':
    p = json.load(open(sys.argv[1]))
    if isinstance(p, dict): p = p['p']
    s = summary(np.array(p)); s['mean_period_triaud_window'] = mean_period(np.array(p), 2454466 - 2457000, 2457754 - 2457000)
    s['mean_period_tess'] = mean_period(np.array(p), 1325, 4060)
    print(json.dumps(s, indent=1))
