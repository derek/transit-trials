#!/usr/bin/env python3
"""Make the orbit player's data file (cases/TTC-0035/quad-sim.json) for the two eclipsing pairs of TIC 454140642.

    python3 cases/TTC-0035/scripts/make_quad_sim.py

The player (site/static/quad.js) draws three ellipses: pair A, pair B and the outer orbit (pair B's centre
round pair A's centre), each turning slowly. Shapes, tilts, masses, sizes and light shares are the published
ones (data/kostov2021_table6.json). Each ellipse turns at the paper's computed rate (one full turn in 70, 97
and 472 years). Only two numbers per pair are set here, and only so the drawn eclipses fall on the real ones:
the average time between eclipses and where the pair is along its orbit. They are fitted to every eclipse
time we have that is not blended with the other pair's (the paper's 47 and our 24 from TESS). The real
eclipses also wander by up to an hour or so because the pairs pull on each other; a fixed ellipse can't show
that, and the file's `fit` block says by how much the drawn eclipses miss.

Nothing here is a new measurement: it is a picture of the published model.
"""
import csv
import json
import os

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CASE))
BTJD = 2457000.0
YEAR = 365.25
RSUN_AU = 1 / 215.032
LIMB = [0.24, 0.30]      # quadratic limb darkening, typical for 6,200-6,400 K stars in the TESS band


def mean_from_true(nu, e):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return E - e * np.sin(E)


def eclipse_times(o, t_obs, kind):
    """Times of the drawn eclipse of this kind nearest each observed time (same geometry as quad.js:
    primary = second star in front, at true anomaly 270 degrees minus omega; secondary at 90 minus omega)."""
    out = []
    for t in t_obs:
        tt = t
        for _ in range(4):
            w = o['w'] + o['dw'] * (tt - o['t0'])
            nu = (1.5 * np.pi if kind == 'primary' else 0.5 * np.pi) - w
            Mc = mean_from_true(nu, o['e'])
            M = o['M0'] + 2 * np.pi * (tt - o['t0']) / o['P']
            dM = (Mc - M + np.pi) % (2 * np.pi) - np.pi
            tt = tt + dM / (2 * np.pi / o['P'] + o['dw'])
        out.append(tt)
    return np.array(out)


def main():
    pub = json.load(open(os.path.join(CASE, 'data', 'kostov2021_table6.json')))
    st, orb = pub['stars'], pub['orbits']
    t0 = pub['epoch_bjd'] - BTJD
    names = ['Aa', 'Ab', 'Ba', 'Bb']
    light = np.array([st[n]['tess_light'] for n in names]); light = light / light.sum()

    # every eclipse time we have, not blended with the other pair's
    times = {('A', 'primary'): [], ('A', 'secondary'): [], ('B', 'primary'): [], ('B', 'secondary'): []}
    for r in csv.DictReader(open(os.path.join(CASE, 'data', 'kostov2021_eclipse_times.csv'))):
        times[(r['pair'], 'primary' if float(r['cycle']) % 1 == 0 else 'secondary')].append(float(r['bjd']) - BTJD)
    cmp = json.load(open(os.path.join(CASE, 'data', 'compare.json')))
    for r in cmp['eclipses']:
        if not r['blended_with_other_pair'] and r['err_min'] < 3 and r['sector'] == 98:   # 2018-2020 TESS times are in the paper's list
            times[(r['pair'], r['kind'])].append(r['btjd'])

    orbits, fit = {}, {}
    for p in ('A', 'B'):
        o0 = orb[p]
        dw = 2 * np.pi / (pub['apsidal_period_years_numerical'][p] * YEAR)
        Pe = o0['mean_eclipse_period_days']
        base = dict(a=o0['a_rsun'], e=o0['e'], i=np.radians(o0['i_deg']), O=np.radians(o0['Omega_deg']),
                    w=np.radians(o0['omega_deg']), dw=dw, t0=t0)

        def build(x):
            n = 2 * np.pi / (Pe + x[0] * 1e-3) - dw          # mean motion that gives this average eclipse period
            return dict(base, P=2 * np.pi / n, M0=2 * np.pi * (pub['epoch_bjd'] - o0['tau_bjd']) / o0['P_days'] + x[1] * 1e-2)

        def resid(x):
            o = build(x)
            return np.concatenate([(eclipse_times(o, np.array(v), k) - np.array(v)) * 1440
                                   for (pp, k), v in times.items() if pp == p and v])
        r = least_squares(resid, [0.0, 0.0])
        o = build(r.x)
        res = resid(r.x)
        orbits[p] = {k: round(float(v), 8) for k, v in o.items()}
        fit[p] = {'n_eclipses': int(len(res)), 'rms_minutes': round(float(np.sqrt(np.mean(res ** 2))), 1),
                  'max_minutes': round(float(np.max(np.abs(res))), 1),
                  'mean_eclipse_period_days': round(float(Pe + r.x[0] * 1e-3), 6)}
    oo = orb['AB']
    mA, mB = st['Aa']['mass'] + st['Ab']['mass'], st['Ba']['mass'] + st['Bb']['mass']
    orbits['AB'] = {'a': round(oo['a_rsun'] * RSUN_AU, 6), 'e': oo['e'], 'i': round(np.radians(oo['i_deg']), 8),
                    'O': round(np.radians(oo['Omega_deg']), 8), 'w': round(np.radians(oo['omega_deg']), 8),
                    'dw': round(2 * np.pi / (pub['apsidal_period_years_numerical']['AB'] * YEAR), 12),
                    'P': oo['P_days'], 't0': t0, 'M0': round(2 * np.pi * (pub['epoch_bjd'] - oo['tau_bjd']) / oo['P_days'], 8)}
    out = {
        'tic': 454140642, 'quad': True,
        'made_by': 'cases/TTC-0035/scripts/make_quad_sim.py',
        'source': 'cases/TTC-0035/data/kostov2021_table6.json',
        'note': ('Angles in radians; z points away from Earth; times in days (BJD - 2457000). Pair sizes in solar radii, '
                 'the outer orbit in AU (pair B\'s centre round pair A\'s). Each ellipse turns at a fixed rate (dw, radians a day); '
                 'no gravity is computed in the player.'),
        'names': ['larger star of pair A', 'smaller star of pair A', 'larger star of pair B', 'smaller star of pair B'],
        'masses': [st[n]['mass'] for n in names], 'radii': [st[n]['radius'] for n in names],
        'light': [round(float(v), 4) for v in light], 'limb': LIMB,
        'periods': [fit['A']['mean_eclipse_period_days'], fit['B']['mean_eclipse_period_days'], oo['P_days']],
        'orbits': orbits, 'fit': fit,
        'years': [2008.0, 2032.0], 'measured_years': [2008, 2026], 'start_year': 2025.97,
        'caveat': ('Drawn from the published orbits (Kostov et al. 2021) as three slowly turning ellipses. The real pairs '
                   'also tug each other\'s eclipses earlier and later by up to about an hour; the drawn eclipses fall within '
                   f'{max(fit["A"]["max_minutes"], fit["B"]["max_minutes"]):.0f} minutes of the {fit["A"]["n_eclipses"] + fit["B"]["n_eclipses"]} '
                   'measured ones we checked (2008 to 2026). Which way is "up" on the sky is not known from eclipses alone.'),
    }
    json.dump(out, open(os.path.join(CASE, 'quad-sim.json'), 'w'), indent=1)
    print(json.dumps(fit, indent=1))


if __name__ == '__main__':
    main()
