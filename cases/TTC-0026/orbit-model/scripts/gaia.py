"""Step 6: what Gaia should see, and what Gaia DR3 already saw.

The eclipse timing fixes the outer orbit's period, shape, timing and the size of the pair's swing along our line
of sight (a12 sin i). It cannot tell how the orbit is tilted (i) or turned on the sky (Omega), how heavy the third
star really is (only a minimum), or how much light it gives. Gaia measures the system's light-centre on the sky,
which moves on the same orbit, so:

1. For each sampled timing orbit, draw a tilt (random orientation: cos i uniform), a turn on the sky (uniform)
   and a pair mass (range in PAIR_MASS); the third star's mass then follows from the mass function. Two cases
   for its light: an ordinary main-sequence star (light from its mass, MS table below) or a dark one (no light:
   a white dwarf, or a pair of faint dwarfs).
2. DR3 back-check: Gaia DR3 fitted this star's path from 25 Jul 2014 to 28 May 2017 with a curved path
   (Acceleration7: position, motion, parallax and a constant curvature; Acceleration9 adds a change of
   curvature). We put each simulated light-centre track at Gaia's own look times and scan directions (GOST,
   data/gost_looks_waltz_beacon.csv), fit Gaia's model along the scan, and compare the numbers that do not depend
   on the orbit's unknown turn on the sky: the size of the curvature, the size of its change, and the angle
   between them. Gaia's formal errors are too small for these stars (its goodness-of-fit is 6 and 15), and our
   along-scan simulation is not Gaia's full pipeline, so each number is compared with a 15% allowance
   (30% as a check), and the angle with 15 degrees.
   Beacon is also a Hipparcos star: Kervella et al. (2022) measured how much its motion in 2016 differs from its
   average 1991-2016 motion (2.60 +- 0.08 km/s). The same simulated tracks give that number too.
3. Each draw gets a weight from how well it matches DR3; the weighted draws are the forecast for Gaia DR4: the
   light-centre's orbit size on the sky (mas), its tilt, the third star's true mass, and the swing of the pair's
   average radial velocity.

Usage: gaia.py waltz|beacon [n_draws_per_orbit]"""
from common import *
import pandas as pd
import ltte as L

s = star(sys.argv[1]); K = int(sys.argv[2]) if len(sys.argv) > 2 else 60
rng = np.random.default_rng(7)
G = 2.959122082855911e-4            # AU^3 Msun^-1 day^-2
AUD = 1731.45683                    # km/s per AU/day
AU_MIN = 1.495978707e8 / 299792.458 / 60

# Gaia DR3 (gaiadr3.nss_acceleration_astro and gaia_source, queried 29 Nov 2026 through the Heidelberg TAP copy)
DR3 = {
    'waltz': dict(sol='Acceleration7', plx=2.610486, G=14.674343, acc=(1.0396423, 1.8105450), acc_err=(0.0757855, 0.0715228),
                  gof=5.9090943, pma=None, ruwe=2.1956),
    'beacon': dict(sol='Acceleration9', plx=9.717132, G=7.9545827, acc=(-4.4764736, 3.4660152), acc_err=(0.0916399, 0.1325814),
                   jerk=(-10.5416009, 12.7299278), jerk_err=(0.4717045, 0.3730257), gof=15.180488,
                   pma=dict(dVt=2.59632, e_dVt=0.0751, snr=34.57, source='Kervella et al. 2022, J/A+A/657/A7/tablea1'), ruwe=5.909),
}[s['key']]
# pair mass (Suns): Beacon from the 1976 spectroscopic orbit (K1 = 45 km/s, SB9 #980) and an F5 primary of
# 1.35-1.55 Suns (Gaia: M_G = 2.9, slightly above the main sequence); Waltz unweighed: a K dwarf and an M dwarf
# from the eclipse depths and Gaia's brightness (see masses.py)
PAIR_MASS = {'waltz': (1.0, 1.35), 'beacon': (1.75, 2.05)}[s['key']]
A_G = {'waltz': 0.12, 'beacon': 0.03}[s['key']]       # extinction in G (rough; both are off the Galactic plane)
# main-sequence absolute G magnitude against mass (approximate, after Mamajek's dwarf table)
MS_M = np.array([0.08, 0.10, 0.15, 0.20, 0.30, 0.40, 0.47, 0.54, 0.60, 0.64, 0.69, 0.73, 0.80, 0.88, 0.93, 1.00, 1.08, 1.18, 1.30, 1.40, 1.60, 2.00])
MS_G = np.array([15.5, 14.5, 13.2, 12.3, 11.0, 10.0, 9.3, 8.6, 8.0, 7.5, 7.0, 6.6, 6.0, 5.5, 5.1, 4.67, 4.4, 3.9, 3.4, 3.0, 2.4, 1.5])
MG_sys = DR3['G'] + 5 * np.log10(DR3['plx'] / 100) - A_G

P = pd.read_csv(os.path.join(s['data'], 'posterior_full.csv'))
gost = pd.read_csv(os.path.join(ROOT, 'cases', 'TTC-0026', 'orbit-model', 'data', 'gost_looks_waltz_beacon.csv'), skipinitialspace=True)
gost.columns = [c.split('[')[0].strip() for c in gost.columns]
gost = gost[gost['Target'] == s['case']]
tb = gost['ObservationTimeAtBarycentre'].values - 2457000.0       # BTJD (TCB vs TDB: seconds, ignored)
psi = gost['scanAngle'].values; pf = gost['parallaxFactorAlongScan'].values
T_DR3 = (tb >= 2456863.94 - 2457000) & (tb <= 2457901.86 - 2457000)       # 25 Jul 2014 - 28 May 2017
T_REF = 2457389.0 - 2457000                                              # J2016.0
DR4_END = 2458869.42 - 2457000                                           # 20 Jan 2020


def orbit_xy(tt, P2, tp, e, w, a, inc, Om):
    """Sky offsets (dRA*, dDec) of a body on an orbit of semi-major axis a with argument w (its own z axis away
    from Earth, as in the timing model), node Om. Arrays broadcast over draws (rows) and times (columns)."""
    v = L.true_anom(tt, P2, tp, e)
    r = a * (1 - e * e) / (1 + e * np.cos(v)); u = v + w
    X = r * (np.cos(Om) * np.cos(u) - np.sin(Om) * np.sin(u) * np.cos(inc))   # north
    Y = r * (np.sin(Om) * np.cos(u) + np.cos(Om) * np.sin(u) * np.cos(inc))   # east
    return Y, X                                                                   # (dRA*, dDec)


def design(t, psi, pf, order):
    ty = (t - T_REF) / 365.25
    cols = [np.sin(psi), np.cos(psi), pf, ty * np.sin(psi), ty * np.cos(psi)]
    if order >= 2: cols += [0.5 * ty ** 2 * np.sin(psi), 0.5 * ty ** 2 * np.cos(psi)]
    if order >= 3: cols += [ty ** 3 / 6 * np.sin(psi), ty ** 3 / 6 * np.cos(psi)]
    return np.vstack(cols).T


ORDER = 3 if DR3['sol'] == 'Acceleration9' else 2
Mdr3 = design(tb[T_DR3], psi[T_DR3], pf[T_DR3], ORDER); Pinv = np.linalg.pinv(Mdr3)
M5 = design(tb[T_DR3], psi[T_DR3], pf[T_DR3], 1); P5 = np.linalg.pinv(M5)


def obs_numbers(acc, jerk=None):
    out = dict(acc=float(np.hypot(*acc)))
    if jerk is not None:
        out['jerk'] = float(np.hypot(*jerk))
        out['angle'] = float(np.degrees(np.arccos(np.dot(acc, jerk) / (np.hypot(*acc) * np.hypot(*jerk)))))
    return out


OBS = obs_numbers(np.array(DR3['acc']), np.array(DR3['jerk']) if 'jerk' in DR3 else None)

# ---- draws
idx = np.repeat(np.arange(len(P)), K)
d = P.iloc[idx].reset_index(drop=True); N = len(d)
e = d['sqecw'].values ** 2 + d['sqesw'].values ** 2; w = np.arctan2(d['sqesw'].values, d['sqecw'].values)
P2 = d['P2'].values; tp = d['tp'].values; a12sini = d['A'].values / AU_MIN
cosi = rng.uniform(0, 1, N); inc = np.arccos(cosi); sini = np.sqrt(1 - cosi ** 2)
Om = rng.uniform(0, 2 * np.pi, N)
M12 = rng.uniform(*PAIR_MASS, N)
fm = a12sini ** 3 / (P2 / 365.25) ** 2
m3 = np.full(N, 0.5)
for _ in range(80):
    m3 = (fm * (M12 + m3) ** 2) ** (1 / 3) / sini
a_rel = (G * (M12 + m3) * (P2 / 2 / np.pi) ** 2) ** (1 / 3)              # AU, third star about the pair
B = m3 / (M12 + m3)
L_sys = 10 ** (-0.4 * MG_sys)
L3 = np.where(m3 <= MS_M[-1], 10 ** (-0.4 * np.interp(m3, MS_M, MS_G)), np.inf)
beta_ms = L3 / L_sys                                                         # third star's share of all the light
cases = {'ordinary': beta_ms, 'dark': np.zeros(N)}

res = {}
t_dr3 = tb[T_DR3][None, :]
for name, beta in cases.items():
    ok = beta < 0.9
    # light-centre = pair's motion scaled by (B - beta)/B  (the pair moves opposite the third star)
    scale = (B - beta) / B
    ra, de = orbit_xy(t_dr3, P2[:, None], tp[:, None], e[:, None], w[:, None], (a12sini / sini * scale)[:, None] * DR3['plx'],
                      inc[:, None], Om[:, None])
    wAL = ra * np.sin(psi[T_DR3])[None, :] + de * np.cos(psi[T_DR3])[None, :]
    c = wAL @ Pinv.T
    acc = c[:, 5:7]; num = dict(acc=np.hypot(acc[:, 0], acc[:, 1]))
    if ORDER == 3:
        jerk = c[:, 7:9]; num['jerk'] = np.hypot(jerk[:, 0], jerk[:, 1])
        num['angle'] = np.degrees(np.arccos(np.clip(np.sum(acc * jerk, 1) / (num['acc'] * num['jerk']), -1, 1)))
    if DR3['pma']:
        # 2016 motion (five-parameter fit, as in EDR3) minus the 1991.25 -> 2016.0 average motion of the light-centre
        c5 = wAL @ P5.T; pm16 = c5[:, 3:5]
        t_hip = 2448349.0625 - 2457000
        r_h = orbit_xy(np.array([[t_hip]]), P2[:, None], tp[:, None], e[:, None], w[:, None], (a12sini / sini * scale)[:, None] * DR3['plx'], inc[:, None], Om[:, None])
        r_g = orbit_xy(np.array([[T_REF]]), P2[:, None], tp[:, None], e[:, None], w[:, None], (a12sini / sini * scale)[:, None] * DR3['plx'], inc[:, None], Om[:, None])
        pmHG = np.c_[(r_g[0] - r_h[0])[:, 0], (r_g[1] - r_h[1])[:, 0]] / ((T_REF - t_hip) / 365.25)
        num['dVt'] = np.hypot(*(pm16 - pmHG).T) * 4.74047 / DR3['plx']
    out = {}
    for frac in (0.15, 0.30):
        chi2 = ((num['acc'] - OBS['acc']) / (frac * OBS['acc'])) ** 2
        if ORDER == 3:
            chi2 += ((num['jerk'] - OBS['jerk']) / (frac * OBS['jerk'])) ** 2 + ((num['angle'] - OBS['angle']) / 15.0) ** 2
        if DR3['pma']:
            chi2 += ((num['dVt'] - DR3['pma']['dVt']) / (frac * DR3['pma']['dVt'])) ** 2
        wt = np.where(ok, np.exp(-0.5 * (chi2 - np.min(chi2[ok]))), 0.0)
        ev = float(np.mean(np.where(ok, np.exp(-0.5 * chi2), 0.0)))          # average match: compares the two light cases
        wt = wt / wt.sum(); neff = float(1 / np.sum(wt ** 2))
        def wq(x):
            o = np.argsort(x); cw = np.cumsum(wt[o]); return [float(np.interp(qq, cw, x[o])) for qq in (0.025, 0.16, 0.5, 0.84, 0.975)]
        alpha = a_rel * np.abs(B - beta) * DR3['plx']                       # light-centre orbit semi-major axis (mas)
        Kpair = 2 * np.pi * a12sini / (P2 * np.sqrt(1 - e * e)) * AUD      # pair's systemic-velocity semi-amplitude (km/s)
        incd = np.degrees(inc)
        out[f'allowance_{int(frac * 100)}pct'] = dict(
            mean_match=ev, effective_draws=neff,
            prior=dict(m3=wq.__wrapped__(m3) if hasattr(wq, '__wrapped__') else None),
            alpha_mas=wq(alpha), inclination_deg=wq(incd), m3_Msun=wq(m3), beta=wq(beta), P2_days=wq(P2), e=wq(e),
            w_pair_deg=wq(np.degrees(w) % 360), K_pair_kms=wq(Kpair), a_rel_AU=wq(a_rel),
            P_m3_over_1=float(np.sum(wt[m3 > 1.0])),
            sim_dr3=dict((k, wq(v)) for k, v in num.items()))
        out[f'allowance_{int(frac * 100)}pct'].pop('prior')
    # unweighted (before Gaia DR3): what the timing alone allows
    out['before_dr3'] = dict(alpha_mas=[float(v) for v in np.percentile(a_rel * np.abs(B - beta) * DR3['plx'], [2.5, 16, 50, 84, 97.5])],
                             m3_Msun=[float(v) for v in np.percentile(m3, [2.5, 16, 50, 84, 97.5])],
                             sim_dr3=dict((k, [float(x) for x in np.percentile(v[ok], [2.5, 16, 50, 84, 97.5])]) for k, v in num.items()))
    res[name] = out
summ = dict(star=s['name'], tic=s['tic'], gaia_dr3=s['gaia'], dr3=DR3, observed=OBS, pair_mass_range=PAIR_MASS, MG_system=MG_sys,
            draws=N, draws_per_orbit=K, look_times_dr3=int(T_DR3.sum()), look_times_dr4=int((tb <= DR4_END).sum()), cases=res,
            note='quantiles are 2.5, 16, 50, 84, 97.5 per cent; mean_match compares the ordinary and dark light cases')
dump(summ, os.path.join(s['data'], 'gaia_forecast.json'))
for name in res:
    r = res[name]['allowance_15pct']
    print(name, 'match %.3g' % r['mean_match'], 'neff %.0f' % r['effective_draws'], 'alpha', np.round(r['alpha_mas'], 2), 'i', np.round(r['inclination_deg'], 0),
          'm3', np.round(r['m3_Msun'], 2), 'beta', np.round(r['beta'], 3), 'P(m3>1)', round(r['P_m3_over_1'], 3))
    print('   sim DR3', {k: np.round(v, 2) for k, v in r['sim_dr3'].items()}, 'before DR3 m3', np.round(res[name]['before_dr3']['m3_Msun'], 2), 'sim', {k: np.round(v, 2) for k, v in res[name]['before_dr3']['sim_dr3'].items()})
print('observed', OBS, DR3.get('pma'))
