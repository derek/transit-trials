#!/usr/bin/env python3
"""Integrate the published orbits of TIC 454140642 (Kostov et al. 2021, ApJ 917, 93, Table 6) and list
the eclipse times they predict.

    python3 cases/TTC-0035/scripts/nbody.py            # writes data/model_eclipses.csv and data/model_check.json

In plain words: the paper gives where the four stars were on 2018-11-18 (their "osculating" orbits at
BJD 2458437.5). We start four stars there and let gravity (REBOUND, IAS15 integrator, Newtonian only, no tides or
relativity, which add about 0.1% to the orbits' turning) move them from 2008 to 2028, and note every time one star
of a pair passes in front of the other, plus the light-travel time across the 432-day orbit. Nothing here is fitted
to TESS: every number comes from the paper. The script then compares the result with the paper's own 47 eclipse
times (Tables 4 and 5), as a check that the orbit angles are read the right way round.

Angle conventions are not spelled out in the paper. We try the four combinations of (a) which way the line of
sight points and (b) whether the outer orbit is B around A or A around B, and keep the one that fits the paper's
eclipse times; all four are reported in model_check.json.
"""
import csv
import json
import os

import numpy as np
import rebound

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
G = 2.959122082855911e-4            # AU^3 / (Msun day^2)
C_AU_D = 173.1446326846693          # speed of light, AU per day
RSUN = 1 / 215.032                  # AU
T0 = 2458437.5                      # epoch of the osculating elements (BJD)

# Kostov et al. 2021, Table 6 (median values); masses in Suns, radii in Suns
M = {'Aa': 1.195, 'Ab': 1.146, 'Ba': 1.146, 'Bb': 1.105}
R = {'Aa': 1.255, 'Ab': 1.161, 'Ba': 1.161, 'Bb': 1.091}
ORB = {   # P days, e, omega deg, tau (periastron) BJD, i deg, Omega deg
    'A': dict(P=13.61594, e=0.07449, w=161.21, tau=2458437.0411, i=87.55, O=-0.13),
    'B': dict(P=10.39063, e=0.02700, w=190.89, tau=2458443.3691, i=87.52, O=0.0),
    'AB': dict(P=432.1, e=0.32285, w=325.77, tau=2459070.05, i=87.69, O=-0.15),
}
T_START, T_END = 2454700.0, 2461900.0       # Nov 2008 (first WASP eclipse) to 2028
DT = 0.01                                   # days between samples (eclipses last about 7 hours)


def build(flip_los, b_around_a):
    """A simulation at T0. flip_los: the observer looks along +z instead of -z (so omega is measured the other
    way round on the sky). b_around_a: the outer orbit's elements are those of B's centre relative to A's."""
    s = 1.0 if not flip_los else -1.0
    def rel(o, mtot):
        Mmean = 2 * np.pi * (T0 - o['tau']) / o['P']
        sim = rebound.Simulation(); sim.G = G
        sim.add(m=mtot)
        sim.add(m=0, P=o['P'], e=o['e'], omega=np.radians(o['w']), M=Mmean, inc=np.radians(o['i']),
                Omega=np.radians(o['O']), primary=sim.particles[0])
        p = sim.particles[1]
        return np.array([p.x, p.y, s * p.z]), np.array([p.vx, p.vy, s * p.vz])
    mA, mB = M['Aa'] + M['Ab'], M['Ba'] + M['Bb']
    rA, vA = rel(ORB['A'], mA)          # Ab relative to Aa
    rB, vB = rel(ORB['B'], mB)          # Bb relative to Ba
    rO, vO = rel(ORB['AB'], mA + mB)    # B relative to A (or A relative to B)
    if not b_around_a:
        rO, vO = -rO, -vO
    # centres of the two pairs about the system's balance point
    cA, wA = -rO * mB / (mA + mB), -vO * mB / (mA + mB)
    cB, wB = rO * mA / (mA + mB), vO * mA / (mA + mB)
    sim = rebound.Simulation(); sim.G = G; sim.integrator = 'ias15'
    for name, c, v, r, vr, mp, ms in (('A', cA, wA, rA, vA, M['Aa'], M['Ab']), ('B', cB, wB, rB, vB, M['Ba'], M['Bb'])):
        f = ms / (mp + ms)
        sim.add(m=mp, x=c[0] - f * r[0], y=c[1] - f * r[1], z=c[2] - f * r[2], vx=v[0] - f * vr[0], vy=v[1] - f * vr[1], vz=v[2] - f * vr[2])
        sim.add(m=ms, x=c[0] + (1 - f) * r[0], y=c[1] + (1 - f) * r[1], z=c[2] + (1 - f) * r[2],
                vx=v[0] + (1 - f) * vr[0], vy=v[1] + (1 - f) * vr[1], vz=v[2] + (1 - f) * vr[2])
    sim.move_to_com()
    sim.t = T0
    return sim


def run(sim, t_from, t_to):
    """Positions of the four stars every DT days from t_from to t_to (either direction)."""
    ts = np.arange(t_from, t_to, DT if t_to > t_from else -DT)
    out = np.empty((len(ts), 4, 3))
    for k, t in enumerate(ts):
        sim.integrate(t, exact_finish_time=1)
        for j in range(4):
            p = sim.particles[j]
            out[k, j] = (p.x, p.y, p.z)
    return ts, out


def eclipses(ts, pos, j1, j2, names):
    """Times (as seen from Earth, with light-travel time) when the pair (j1, j2) lines up, which star is in front,
    and the closest sky separation in units of the summed radii. The observer is at z = -infinity: smaller z is
    nearer to us, and light from larger z arrives later."""
    d = pos[:, j2, :2] - pos[:, j1, :2]
    sep2 = (d ** 2).sum(1)
    k = np.where((sep2[1:-1] < sep2[:-2]) & (sep2[1:-1] <= sep2[2:]))[0] + 1
    rsum = (R[names[0]] + R[names[1]]) * RSUN
    m1, m2 = M[names[0]], M[names[1]]
    rows = []
    for i in k:
        y0, y1, y2 = sep2[i - 1], sep2[i], sep2[i + 1]
        den = y0 - 2 * y1 + y2
        u = 0.5 * (y0 - y2) / den if den else 0.0          # parabola through three samples
        t = ts[i] + u * (ts[i + 1] - ts[i])
        zc = (m1 * pos[i, j1, 2] + m2 * pos[i, j2, 2]) / (m1 + m2)
        front = names[1] if pos[i, j2, 2] < pos[i, j1, 2] else names[0]
        rows.append((t + zc / C_AU_D, front, np.sqrt(max(y1 - den * u * u / 4, 0)) / rsum))
    return rows


def simulate(flip_los, b_around_a):
    sim = build(flip_los, b_around_a)
    tb, pb = run(sim, T0, T_START)
    sim = build(flip_los, b_around_a)
    tf, pf = run(sim, T0, T_END)
    ts = np.concatenate([tb[::-1], tf[1:]]); pos = np.concatenate([pb[::-1], pf[1:]])
    out = []
    for pair, j1, j2, names in (('A', 0, 1, ('Aa', 'Ab')), ('B', 2, 3, ('Ba', 'Bb'))):
        for t, front, s in eclipses(ts, pos, j1, j2, names):
            if s < 1:                                        # the discs overlap: a real eclipse
                kind = 'primary' if front == names[1] else 'secondary'   # the smaller star in front of the larger
                out.append((pair, t, kind, s))
    return out


def match(model, obs):
    """O-C (minutes) of each published eclipse time against the nearest model eclipse of the same pair and kind."""
    res = []
    for r in obs:
        kind = 'primary' if float(r['cycle']) % 1 == 0 else 'secondary'
        ts = np.array([m[1] for m in model if m[0] == r['pair'] and m[2] == kind])
        if not len(ts):
            res.append(np.nan); continue
        res.append((float(r['bjd']) - ts[np.argmin(abs(ts - float(r['bjd'])))]) * 1440)
    return np.array(res)


def main():
    obs = list(csv.DictReader(open(os.path.join(CASE, 'data', 'kostov2021_eclipse_times.csv'))))
    trials, best = {}, None
    for flip in (False, True):
        for bab in (True, False):
            model = simulate(flip, bab)
            oc = match(model, obs)
            rms = float(np.sqrt(np.nanmean(oc ** 2)))
            key = f'line_of_sight_{"plus" if flip else "minus"}_z__outer_{"B_around_A" if bab else "A_around_B"}'
            trials[key] = {'rms_minutes': round(rms, 2), 'n': int(np.isfinite(oc).sum())}
            print(key, round(rms, 2))
            if best is None or rms < best[0]:
                best = (rms, key, model, oc)
    rms, key, model, oc = best
    with open(os.path.join(CASE, 'data', 'model_eclipses.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['pair', 'bjd', 'kind', 'impact_in_summed_radii'])
        for m in model:
            w.writerow([m[0], f'{m[1]:.5f}', m[2], f'{m[3]:.3f}'])
    tess = [r for r, o in zip(obs, oc) if 2458400 < float(r['bjd']) < 2459300]
    json.dump({
        'what': 'Eclipse times predicted by integrating the published orbits (Kostov et al. 2021, Table 6), compared with the paper\'s own eclipse times (Tables 4-5).',
        'source': 'Kostov et al. 2021, ApJ 917, 93 (arXiv:2105.12586); eclipse times in data/kostov2021_eclipse_times.csv',
        'integrator': f'REBOUND {rebound.__version__} IAS15, Newtonian point masses, sampled every {DT} d, light-travel time added',
        'conventions_tried': trials,
        'kept': key,
        'rms_minutes_all': round(rms, 2),
        'n_all': int(np.isfinite(oc).sum()),
        'rms_minutes_tess_and_followup_2018_2021': round(float(np.sqrt(np.nanmean(np.array([o for r, o in zip(obs, oc) if 2458400 < float(r['bjd'])]) ** 2))), 2),
        'per_eclipse': [{'pair': r['pair'], 'bjd': float(r['bjd']), 'cycle': float(r['cycle']), 'o_minus_c_min': round(float(o), 2)} for r, o in zip(obs, oc)],
    }, open(os.path.join(CASE, 'data', 'model_check.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
