#!/usr/bin/env python3
"""Make the orbit player's data file (cases/<folder>/orbit-sim.json) for a triple star with a fitted outer orbit.

    python3 site/tools/make_orbit_sim.py TTC-0032

For triples whose third star is known only from eclipse timing (a light-travel-time fit), as Trinity, Waltz
and Beacon were done by hand (cases/TTC-0005, cases/TTC-0026/orbit-model/scripts/make_sim.py). The file holds
two fixed ellipses, one row per tenth of a year from 1990 to 2060:

- the outer orbit from the timing fit (period, time of periastron, eccentricity, angle and light-time swing);
  the third star's mass comes from the swing at the drawn tilt (edge-on, 90 degrees, unless the inputs give
  another), so an edge-on drawing shows the smallest mass the timing allows;
- the eclipsing pair from its period, one measured deep-eclipse time and the second eclipse's phase (which
  sets a slightly oval orbit when it is not 0.5), with masses and sizes from the case's own `art:` block.
  The pair's tilt and the smaller star's share of the light are then solved so the player draws the two
  eclipse depths that TESS measured, with the third star's share of the light held at the stated value.

Inputs are in cases/<folder>/orbit-model/sim_inputs.yaml (every number with its source). The tool also writes
cases/<folder>/orbit-model/data/best_fit_named.json, which the site tests compare with the player's file.
Re-running gives the same file. Nothing here is a new measurement: it is a picture of the fits, and the
choices made only for the picture go in the `caveat` the page shows under the player.
"""
import argparse
import json
import os
import sys

import numpy as np
import yaml
from scipy.optimize import brentq, least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
G = 2.959122082855911e-4            # AU^3 / (Msun day^2)
RSUN = 1 / 215.032                  # AU
AU_MIN = 1.495978707e8 / 299792.458 / 60   # light-minutes per AU
COLUMNS = ['t', 'a1', 'e1', 'i1', 'O1', 'w1', 'M1', 'P1', 'a2', 'e2', 'i2', 'O2', 'w2', 'M2', 'P2']


# ---- the same eclipse geometry as site/static/orbit.js, so the solved depths are the drawn ones ----
def kepler(M, e):
    M = (M + np.pi) % (2 * np.pi) - np.pi
    E = M + e * np.sin(M)
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def place(a, e, i, w, M):
    E = kepler(M, e)
    xo, yo = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)
    x1, y1 = np.cos(w) * xo - np.sin(w) * yo, np.sin(w) * xo + np.cos(w) * yo
    return np.array([x1, y1 * np.cos(i), y1 * np.sin(i)])


def mean_from_true(nu, e):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return E - e * np.sin(E)


def blocked(d, rb, rf, u1, u2, n=64):
    if d >= rb + rf:
        return 0.0
    s = 0.0
    for k in range(n):
        q = (k + 0.5) / n
        r = rb * np.sqrt(q)
        if r <= rf - d:
            arc = 1.0
        elif r >= d + rf or r <= d - rf:
            arc = 0.0
        else:
            arc = np.arccos(np.clip((r * r + d * d - rf * rf) / (2 * r * d), -1, 1)) / np.pi
        mu = np.sqrt(1 - q)
        s += arc * (1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2)
    return s / n / (1 - u1 / 3 - u2 / 6)


def drawn_depths(a1, e1, i1, w1, R1, R2, light, limb, P1):
    """Deepest point of each eclipse within +-2 hours of the line-up (star 2 in front first), as orbit.js draws it."""
    out = []
    for front in (1, -1):
        Mc = mean_from_true(front * np.pi / 2 - w1, e1)
        best = 1.0
        for h in np.linspace(-2, 2, 41):          # hours
            p = place(a1, e1, i1, w1, Mc + 2 * np.pi * h / 24 / P1)
            d = np.hypot(p[0], p[1])
            fl = 1 - (light[0] * blocked(d, R1, R2, *limb) if p[2] > 0 else light[1] * blocked(d, R2, R1, *limb))
            best = min(best, fl)
        out.append(1 - best)
    return out


def sec_phase(e, w):
    return ((mean_from_true(-np.pi / 2 - w, e) - mean_from_true(np.pi / 2 - w, e)) / (2 * np.pi)) % 1


def load(path, key=None):
    d = json.load(open(os.path.join(ROOT, path), encoding='utf-8'))
    return d[key] if key else d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    a = ap.parse_args()
    cdir = os.path.join(ROOT, 'cases', a.folder)
    case = yaml.safe_load(open(os.path.join(cdir, 'case.yaml'), encoding='utf-8'))
    inp_path = os.path.join(cdir, 'orbit-model', 'sim_inputs.yaml')
    inp = yaml.safe_load(open(inp_path, encoding='utf-8'))
    tic = int(str(case['id']).split()[-1])

    stars = case['art']['stars']
    m1, m2 = float(stars[0]['mass']), float(stars[1]['mass'])
    R1, R2 = float(stars[0]['radius']), float(stars[1]['radius'])
    M12 = m1 + m2

    o = inp['outer']
    fit = load(o['file'], o.get('key'))
    P2, tp, A, e2, w2 = (float(fit[k]) for k in ('P2', 'tp', 'A_min', 'e', 'w'))
    i2 = np.radians(float(inp.get('outer_tilt_deg', 90.0)))
    a12sini = A / AU_MIN
    fm = a12sini ** 3 / (P2 / 365.25) ** 2
    m3 = brentq(lambda m: (m * np.sin(i2)) ** 3 / (M12 + m) ** 2 - fm, 1e-4, 100)
    a2 = (G * (M12 + m3) * (P2 / 2 / np.pi) ** 2) ** (1 / 3)

    inner = inp['inner']
    P1, t_deep = float(inner['period']), float(inner['t_deep'])
    d_obs = [float(v) for v in inner['depths']]
    a1 = (G * M12 * (P1 / 2 / np.pi) ** 2) ** (1 / 3) / RSUN
    ph = float(inner.get('second_phase', 0.5))
    if abs(ph - 0.5) < 0.002:
        e1, w1 = 0.0, 0.0
    else:   # smallest oval orbit that puts the second eclipse at this phase (equal eclipse lengths: e sin w = 0)
        w1 = 0.0 if ph > 0.5 else np.pi
        e1 = brentq(lambda e: sec_phase(e, w1) - ph, 1e-6, 0.5)

    t3 = inp['third_light']
    l3 = float(load(t3['file'])['stars'][str(tic)]['three_stars']['third_share_RP']) if isinstance(t3, dict) else float(t3)
    limb = [float(v) for v in inp['limb']]

    def light(s2):
        return [(1 - l3) * (1 - s2), (1 - l3) * s2, l3]

    def resid(p):
        return np.array(drawn_depths(a1, e1, np.radians(p[0]), w1, R1, R2, light(p[1]), limb, P1)) - d_obs

    best = None
    for i0 in (89.0, 86.0, 83.0, 80.0):
        for s0 in (0.1, 0.3, 0.5):
            r = least_squares(resid, [i0, s0], bounds=([60, 0.001], [90, 0.95]), diff_step=1e-3)
            if best is None or r.cost < best.cost:
                best = r
    i1_deg, s2 = float(best.x[0]), float(best.x[1])
    L = [round(v, 5) for v in light(s2)]
    L[2] = round(1 - L[0] - L[1], 5)
    got = drawn_depths(a1, e1, np.radians(i1_deg), w1, R1, R2, L, limb, P1)
    miss = max(abs(g - d) for g, d in zip(got, d_obs))
    if miss > 0.005:
        raise SystemExit(f'cannot draw the measured depths {d_obs} with these sizes and light (best {got}); '
                         'check the inputs')

    M_deep = mean_from_true(np.pi / 2 - w1, e1)
    yrs = np.round(np.arange(1990, 2060.001, 0.1), 1)
    T = (yrs - 2000.0) * 365.25 + 2451544.5 - 2457000.0
    i1 = np.radians(i1_deg)
    rows = []
    for t in T:
        M1 = (M_deep + 2 * np.pi * (t - t_deep) / P1) % (2 * np.pi)
        M2 = (2 * np.pi * (t - tp) / P2) % (2 * np.pi)
        rows.append([round(float(v), 6) for v in (t, a1, e1, i1, 0.0, w1 % (2 * np.pi), M1, P1,
                                                   a2, e2, i2, 0.0, w2 % (2 * np.pi), M2, P2)])

    src = os.path.join('cases', a.folder, 'orbit-model', 'data', 'best_fit_named.json')
    named = dict(P1=P1, t_deep=t_deep, e1=e1, w1=w1, i1_deg=i1_deg, a1_Rsun=a1, R1=R1, R2=R2, m1=m1, m2=m2,
                 m3=round(float(m3), 4), i2_deg=float(np.degrees(i2)), P2=P2, e2=e2, w2=w2, Tp2=tp, A_min=A,
                 a12sini_AU=a12sini, a2_AU=a2, light=L, l3=L[2], depths_measured=d_obs,
                 depths_drawn=[round(float(g), 5) for g in got],
                 note=('Written by site/tools/make_orbit_sim.py from orbit-model/sim_inputs.yaml and the case.yaml art '
                       'block. P1, P2, Tp2, t_deep in days (BJD-2457000); angles in radians unless _deg.'))
    os.makedirs(os.path.join(ROOT, os.path.dirname(src)), exist_ok=True)
    json.dump(named, open(os.path.join(ROOT, src), 'w'), indent=1)
    out = dict(
        tic=tic, made_by='site/tools/make_orbit_sim.py',
        source=src,
        note=('Angles in radians; observer on +z; sky orientation (rotation about the line of sight) is not known from '
              'eclipses. Inner sizes in solar radii, outer in AU, times in days (BJD-2457000). Two fixed ellipses (no '
              'gravity model): the outer orbit from the eclipse-timing fit.'),
        masses=[m1, m2, round(float(m3), 4)], radii=[R1, R2], light=L, limb=limb,
        names=inp['names'], caveat=' '.join(inp['caveat'].split()).format(m3=m3, l3=100 * L[2]),
        measured_years=inp['measured_years'], start_year=inp['start_year'],
        columns=COLUMNS, years=[float(y) for y in yrs], rows=rows)
    dst = os.path.join(cdir, 'orbit-sim.json')
    json.dump(out, open(dst, 'w'), separators=(',', ':'))
    print(f'{a.folder}: m3 {m3:.3f} Suns, a2 {a2:.2f} AU, pair tilt {i1_deg:.2f} deg, e1 {e1:.4f}, light {L}, '
          f'depths drawn {[round(float(g), 4) for g in got]} vs measured {d_obs}; {os.path.getsize(dst)} bytes')


if __name__ == '__main__':
    sys.exit(main())
