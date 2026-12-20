#!/usr/bin/env python3
"""Make the orbit player's data file (cases/<folder>/orbit-sim.json) for a triple star with a fitted outer orbit.

    python3 site/tools/make_orbit_sim.py TTC-0032

For triples whose third star is known only from eclipse timing (a light-travel-time fit), as TIC 167304040, TIC 237290473
and HD 160861 were done by hand (cases/TTC-0005, cases/TTC-0026/orbit-model/scripts/make_sim.py). The file holds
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


def gaia_outer(o):
    """Outer orbit from a Gaia DR3 two-body orbit and the eclipse-timing scale factor c that matched it
    (searches/TTS-0073, scripts/orbit.py): the light-time swing is |c| times the swing Gaia's orbit predicts for the
    pair; a negative c flips the sign, i.e. the pair is on the other side of the orbit (w + 180 degrees)."""
    import importlib.util
    import pandas as pd
    spec = importlib.util.spec_from_file_location('tt_gaia_orbit', os.path.join(ROOT, o['orbit_code']))
    orb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(orb)
    rows = pd.read_csv(os.path.join(ROOT, o['file']))
    row = rows[rows.source_id.astype(str) == str(o['source_id'])].iloc[0]
    pr = orb.prediction(row)
    c = float(load(o['scale_file'])[str(o['scale_key'])]['c'])
    w = np.radians(pr['w']) + (np.pi if c < 0 else 0.0)
    inc = pr.get('inc')
    return dict(P2=pr['P'], tp=pr['tp'], A_min=abs(c) * pr['A_s'] / 60, e=pr['e'], w=w,
                tilt_deg=float(inc) if inc is not None and np.isfinite(inc) else None, c=c, gaia_type=pr['type'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    a = ap.parse_args()
    cdir = os.path.join(ROOT, 'cases', a.folder)
    case = yaml.safe_load(open(os.path.join(cdir, 'case.yaml'), encoding='utf-8'))
    inp_path = os.path.join(cdir, 'orbit-model', 'sim_inputs.yaml')
    inp = yaml.safe_load(open(inp_path, encoding='utf-8'))
    tic = int(str(case['id']).split()[-1])

    stars = inp.get('stars') or case['art']['stars']     # inputs file wins; else the case's art block
    m1, m2 = float(stars[0]['mass']), float(stars[1]['mass'])
    M12 = m1 + m2
    inner = inp['inner']
    P1, t_deep = float(inner['period']), float(inner['t_deep'])
    a1 = (G * M12 * (P1 / 2 / np.pi) ** 2) ** (1 / 3) / RSUN
    ph = float(inner.get('second_phase', 0.5))
    limb = [float(v) for v in inp['limb']]

    # ---- outer orbit: a timing fit, a Gaia orbit scaled to the timing, or none (pair only) ----
    o = inp.get('outer') or {}
    pair_only = not o
    extra = {}
    if pair_only:
        P2, tp, A, e2, w2, m3, a2, i2 = 365.25, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, np.pi / 2
    else:
        if o.get('gaia'):
            fit = gaia_outer(o['gaia'])
            extra = dict(gaia_scale_c=fit['c'], gaia_solution=fit['gaia_type'])
        else:
            fit = load(o['file'], o.get('key'))
        P2, tp, A, e2, w2 = (float(fit[k]) for k in ('P2', 'tp', 'A_min', 'e', 'w'))
        tilt = inp.get('outer_tilt_deg', 'gaia' if o.get('gaia') else 90.0)
        if tilt == 'gaia':
            tilt = fit['tilt_deg'] if fit.get('tilt_deg') is not None else 90.0
            tilt = min(tilt, 180 - tilt)     # same sky picture either way round; keeps 0-90
        i2 = np.radians(float(tilt))
        a12sini = A / AU_MIN
        fm = a12sini ** 3 / (P2 / 365.25) ** 2
        m3 = brentq(lambda m: (m * np.sin(i2)) ** 3 / (M12 + m) ** 2 - fm, 1e-4, 100)
        a2 = (G * (M12 + m3) * (P2 / 2 / np.pi) ** 2) ** (1 / 3)

    # ---- the pair: from an eclipse-shape fit, or solved to draw the measured depths ----
    if inner.get('shape'):
        sh = load(inner['shape'])
        v = lambda k: float(sh[k][0])
        rs, k, J = v('r1_plus_r2'), v('k'), v('J')
        # the player calls star 2 "the small star"; if the fit's star 2 is the larger one, swap the names round
        # (sizes, brightness ratio, and the orbit angle by 180 degrees); `stars` and `names` list the larger first
        swapped = k > 1
        if swapped:
            k, J = 1 / k, 1 / J
        R1 = a1 * rs / (1 + k)
        R2 = k * R1
        i1_deg = float(np.degrees(np.arccos(v('cos_i'))))
        if 'ecosw' in sh:
            e1 = float(np.hypot(v('ecosw'), v('esinw')))
            wf = float(np.arctan2(v('esinw'), v('ecosw'))) + (np.pi if swapped else 0.0)
            # t_deep is the fit's main eclipse: after a swap that is the player's "small star behind" line-up
            target = (1 - ph) if swapped else ph
            w1 = min((wf, wf + np.pi), key=lambda w: abs(sec_phase(e1, w) - target))
        else:
            e1, w1 = 0.0, 0.0
        if swapped:
            extra['stars_swapped'] = True
        l3 = 0.0 if pair_only else float(inp['third_light'])
        Lp = [1.0, J * k * k]
        L = [round((1 - l3) * Lp[0] / sum(Lp), 5), round((1 - l3) * Lp[1] / sum(Lp), 5)]
        L.append(round(1 - L[0] - L[1], 5))
        got = drawn_depths(a1, e1, np.radians(i1_deg), w1, R1, R2, L, limb, P1)
        d_obs = None
    else:
        R1, R2 = float(stars[0]['radius']), float(stars[1]['radius'])
        d_obs = [float(v) for v in inner['depths']]
        if abs(ph - 0.5) < 0.002:
            e1, w1 = 0.0, 0.0
        else:   # smallest oval orbit that puts the second eclipse at this phase (equal eclipse lengths: e sin w = 0)
            w1 = 0.0 if ph > 0.5 else np.pi
            e1 = brentq(lambda e: sec_phase(e, w1) - ph, 1e-6, 0.5)
        t3 = inp.get('third_light', 0.0)
        l3 = float(load(t3['file'])['stars'][str(tic)]['three_stars']['third_share_RP']) if isinstance(t3, dict) else float(t3)

        def light(s2):
            return [(1 - l3) * (1 - s2), (1 - l3) * s2, l3]

        def resid(p):
            return np.array(drawn_depths(a1, e1, np.radians(p[0]), w1, R1, R2, light(p[1]), limb, P1)) - d_obs

        best = None
        # starting tilts spread over where the stars can overlap at all (a wide orbit only eclipses near 90 degrees)
        i_starts = [float(np.degrees(np.arccos(min(1.0, f * (R1 + R2) / a1)))) for f in (0.1, 0.5, 0.8, 0.95, 1.05)]
        for i0 in i_starts:
            for s0 in (0.002, 0.1, 0.3, 0.5):
                r = least_squares(resid, [i0, s0], bounds=([60, 0.0], [90, 0.95]), x_scale=[0.1, 0.1], diff_step=1e-4)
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
    if pair_only and L[2] != 0:
        raise SystemExit('a pair-only player cannot give light to a third star')

    # mean anomaly at t_deep: the player's "small star in front" line-up, or the other one after a swap
    M_deep = mean_from_true((-1 if extra.get('stars_swapped') else 1) * np.pi / 2 - w1, e1)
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
                 a2_AU=a2, light=L, l3=L[2], depths_measured=d_obs, pair_only=pair_only,
                 depths_drawn=[round(float(g), 5) for g in got], **extra,
                 note=('Written by site/tools/make_orbit_sim.py from orbit-model/sim_inputs.yaml (and the case.yaml art '
                       'block when the inputs give no stars). P1, P2, Tp2, t_deep in days (BJD-2457000); angles in radians '
                       'unless _deg. A pair-only file has a placeholder outer orbit (third star of zero mass and light) '
                       'that the player does not draw.'))
    os.makedirs(os.path.join(ROOT, os.path.dirname(src)), exist_ok=True)
    json.dump(named, open(os.path.join(ROOT, src), 'w'), indent=1)
    names = list(inp['names']) + ([''] if pair_only else [])
    out = dict(
        tic=tic, made_by='site/tools/make_orbit_sim.py',
        source=src,
        note=('Angles in radians; observer on +z; sky orientation (rotation about the line of sight) is not known from '
              'eclipses. Inner sizes in solar radii, outer in AU, times in days (BJD-2457000). ' +
              ('Pair only: no third star is drawn.' if pair_only else
               'Two fixed ellipses (no gravity model): the outer orbit from the eclipse timing.')),
        masses=[m1, m2, round(float(m3), 4)], radii=[round(R1, 4), round(R2, 4)], light=L, limb=limb,
        names=names, caveat=' '.join(inp['caveat'].split()).format(m3=m3, l3=100 * L[2], i1=i1_deg),
        measured_years=inp['measured_years'], start_year=inp['start_year'],
        columns=COLUMNS, years=[float(y) for y in yrs], rows=rows)
    if pair_only:
        out['pair_only'] = True
    dst = os.path.join(cdir, 'orbit-sim.json')
    json.dump(out, open(dst, 'w'), separators=(',', ':'))
    print(f'{a.folder}: {"pair only" if pair_only else f"m3 {m3:.3f} Suns, a2 {a2:.2f} AU, outer tilt {np.degrees(i2):.0f}"}, '
          f'pair tilt {i1_deg:.2f} deg, e1 {e1:.4f}, R {R1:.2f}/{R2:.2f}, light {L}, '
          f'depths drawn {[round(float(g), 4) for g in got]} vs measured {d_obs}; {os.path.getsize(dst)} bytes')


if __name__ == '__main__':
    sys.exit(main())
