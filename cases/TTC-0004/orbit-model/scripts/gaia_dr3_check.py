"""Independent check: does the timing-only orbit reproduce Gaia DR3's curved-path (Acceleration9) solution?
Gaia DR3 fitted position, proper motion, parallax, acceleration and its rate of change (jerk) to the star's
along-scan positions from 25 Jul 2014 to 28 May 2017. We take the model's light-centre path (the F star gives
>99% of the light), project it on Gaia's scan direction at each predicted Gaia look (GOST), fit the same
9-parameter motion, and compare acceleration and jerk with Gaia's. The orbit's orientation on the sky
(rotation about the line of sight) is not known from timing, so it is scanned 0-360 deg, both mirror images.
The third star is taken to give beta3 = 4.8% of Gaia's light (light.py)."""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import track, GOST, PLX, DR3_SPAN
OBS = np.array([-0.7309971712146076, -0.6582243384622742, 2.5523644620260195, -3.946910570872628])   # g_ra, g_dec, j_ra, j_dec
ERR = np.array([0.04936706, 0.06363031, 0.22773288, 0.2686001])
T16 = 2457389.0 - 2457000

def gost():
    g = pd.read_csv(GOST, skipinitialspace=True); g = g[g['Target'] == 'TTC-0004']
    t = g['ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]'].values - 2457000 - 18.6 / 86400
    w = t < DR3_SPAN[1]; return t[w], g['scanAngle[rad]'].values[w], g['parallaxFactorAlongScan'].values[w]

def fit_al(t, psi, fal, da, dd):
    tau = (t - T16) / 365.25; s, c = np.sin(psi), np.cos(psi)
    A = np.vstack([s, c, fal, s * tau, c * tau, s * tau ** 2 / 2, c * tau ** 2 / 2, s * tau ** 3 / 6, c * tau ** 3 / 6]).T
    w = da * s + dd * c
    x = np.linalg.lstsq(A, w, rcond=None)[0]
    return x[5:9]   # g_ra, g_dec, j_ra, j_dec

def check(p, plx=PLX, beta3=0.048):
    t, psi, fal = gost(); o = np.argsort(t); t, psi, fal = t[o], psi[o], fal[o]
    tt, tr = track(p, t)
    # light centre: F star (+ red dwarf, 0.3% of the light) and the third star's share beta3 (light.py)
    X = ((1 - beta3) * tr[:, 0] + beta3 * tr[:, 9]) * plx; Y = ((1 - beta3) * tr[:, 1] + beta3 * tr[:, 10]) * plx   # mas
    best = None; grid = []
    for mirror in (1, -1):
        for th in np.radians(np.arange(0, 360, 1.0)):
            ca, sa = np.cos(th), np.sin(th)
            da = ca * X - sa * mirror * Y; dd = sa * X + ca * mirror * Y
            g = fit_al(t, psi, fal, da, dd); chi2 = float(np.sum(((g - OBS) / ERR) ** 2))
            grid.append((mirror, np.degrees(th), chi2))
            if best is None or chi2 < best['chi2']: best = dict(mirror=mirror, theta_deg=float(np.degrees(th)), chi2=chi2, model=g.tolist())
    best['acc_model'] = float(np.hypot(*best['model'][:2])); best['jerk_model'] = float(np.hypot(*best['model'][2:]))
    best['acc_obs'] = float(np.hypot(*OBS[:2])); best['jerk_obs'] = float(np.hypot(*OBS[2:]))
    best['n_looks'] = int(len(t))
    return best, grid

if __name__ == '__main__':
    p = np.array(json.load(open(sys.argv[1]))); p = p[0] if p.ndim > 1 else p
    b, g = check(p); print(json.dumps(b, indent=1))
