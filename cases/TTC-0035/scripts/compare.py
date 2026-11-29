#!/usr/bin/env python3
"""Does the published orbit of TIC 454140642 predict the TESS eclipses of 2025, which the paper never saw?

    python3 cases/TTC-0035/scripts/compare.py      # needs data/tess_eclipses.csv (tess_eclipses.py); about 10 minutes

In plain words:
1. Start the four stars where Kostov et al. 2021 (Table 6) put them on 2018-11-18 and let gravity move them
   (scripts/nbody.py). Put in exactly as printed, the two pairs' starting periods drift away from the paper's own
   eclipse times by hours within two years (the paper warns that these "osculating" periods are not for timing).
   So we nudge only the two starting periods and the two starting positions along their orbits, fitting them to
   the paper's own 47 eclipse times (2008-2021, WASP, TESS and ground telescopes). Masses, sizes, shapes, tilts and
   the 432-day outer orbit stay as published.
2. Then predict every eclipse in TESS sector 98 (Nov 2025 to Jan 2026) and compare with the times we measured
   (scripts/tess_eclipses.py). The paper's data end in January 2021, so sector 98 is a hold-out test of the
   published orbit, 4.9 years (four turns of the outer orbit) later.

Rule, written before the comparison was run (29 Nov 2026): the published model passes if its timing error
(rms) on the sector 98 eclipses is under 3 times its error on the 2018-2020 TESS eclipses, AND under half the error of
a fixed schedule (the paper's mean periods, Table 2). A fixed schedule ignores the two pairs' pull on each other.

Writes data/compare.json and data/model_eclipses.csv (the fitted model's eclipse list, 2008-2028).
"""
import csv
import json
import os

import numpy as np
from scipy.optimize import least_squares

import nbody as nb

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
BTJD = 2457000.0
# Kostov et al. 2021, Table 2: global fitted mean periods and reference primary eclipses (BJD)
FIXED = {'A': (13.6239, 2458454.4688), 'B': (10.3928, 2458445.5610)}
SCALE = np.array([1e-3, 1e-3, 1e-2, 1e-2])     # parameter units: 0.001 d of period, 0.01 d of periastron time


def set_nudge(x, base):
    x = np.asarray(x) * SCALE
    nb.ORB['A'] = dict(base['A'], P=base['A']['P'] + x[0], tau=base['A']['tau'] + x[2])
    nb.ORB['B'] = dict(base['B'], P=base['B']['P'] + x[1], tau=base['B']['tau'] + x[3])


def main():
    base = {k: dict(v) for k, v in nb.ORB.items()}
    obs = list(csv.DictReader(open(os.path.join(CASE, 'data', 'kostov2021_eclipse_times.csv'))))
    err = np.array([max(float(r['err_d']) * 1440, 1.0) for r in obs])    # minutes, at least 1

    nb.DT, nb.T_END = 0.04, 2459300.0
    def resid(x):
        set_nudge(x, base)
        return np.nan_to_num(nb.match(nb.simulate(False, True), obs), nan=1e4) / err
    raw = resid([0, 0, 0, 0]) * err
    fit = least_squares(resid, [2.9, 1.3, 0, 0], x_scale=[0.5, 0.5, 1, 1], diff_step=0.02, max_nfev=60)
    x = fit.x

    nb.DT, nb.T_END = 0.01, 2461900.0
    set_nudge(x, base)
    model = nb.simulate(False, True)
    oc_paper = nb.match(model, obs)
    with open(os.path.join(CASE, 'data', 'model_eclipses.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['pair', 'bjd', 'kind', 'impact_in_summed_radii'])
        for m in model:
            w.writerow([m[0], f'{m[1]:.5f}', m[2], f'{m[3]:.3f}'])

    # our TESS eclipses: which pair and which eclipse each is, by the nearest model eclipse
    tess = list(csv.DictReader(open(os.path.join(CASE, 'data', 'tess_eclipses.csv'))))
    mt = np.array([m[1] for m in model])
    rows = []
    for r in tess:
        t = float(r['btjd']) + BTJD
        near = np.argsort(abs(mt - t))[:2]
        k = near[0]
        blended = abs(mt[near[1]] - t) < 0.35 and model[near[1]][0] != model[k][0]
        pair, kind = model[k][0], model[k][2]
        P, T0 = FIXED[pair]
        # fixed schedule: same eclipse type; the secondary's offset is taken from the paper's own TESS 2018 times
        ref = [float(o['bjd']) for o in obs if o['pair'] == pair and 2458430 < float(o['bjd']) < 2458470
               and (float(o['cycle']) % 1 == 0) == (kind == 'primary')][0]
        lin = ref + np.round((t - ref) / P) * P
        rows.append(dict(sector=int(r['sector']), btjd=float(r['btjd']), err_min=round(float(r['err_d']) * 1440, 2),
                         depth=float(r['depth']), pair=pair, kind=kind, blended_with_other_pair=bool(blended),
                         o_minus_model_min=round((t - mt[k]) * 1440, 2), o_minus_fixed_min=round((t - lin) * 1440, 2)))

    def rms(v):
        v = np.asarray(v, float)
        return round(float(np.sqrt(np.mean(v ** 2))), 2) if len(v) else None
    good = [r for r in rows if not r['blended_with_other_pair'] and r['err_min'] < 3]
    early = [r for r in good if r['sector'] in (5, 32)]
    late = [r for r in good if r['sector'] == 98]
    res = {
        'what': 'Hold-out test of the published orbit (Kostov et al. 2021) on TESS sector 98 eclipses (Nov 2025 - Jan 2026).',
        'rule': 'pass if rms(model, sector 98) < 3 x rms(model, sectors 5+32) and < 0.5 x rms(fixed schedule, sector 98); written before the comparison was run',
        'nudge': {'dP_A_days': round(x[0] * SCALE[0], 5), 'dP_B_days': round(x[1] * SCALE[1], 5),
                  'dtau_A_days': round(x[2] * SCALE[2], 4), 'dtau_B_days': round(x[3] * SCALE[3], 4),
                  'published_P_A': base['A']['P'], 'published_P_B': base['B']['P'],
                  'published_P_errors': [0.00016, 0.00008]},
        'paper_times_rms_min_as_published': rms(raw[np.isfinite(raw)]),
        'paper_times_rms_min_after_nudge': rms(oc_paper[np.isfinite(oc_paper)]),
        'paper_tess_2018_2021_rms_min_after_nudge': rms([o for r, o in zip(obs, oc_paper) if float(r['bjd']) > 2458400]),
        'n_tess_eclipses': len(rows), 'n_used': len(good),
        'rms_model_sectors_5_32_min': rms([r['o_minus_model_min'] for r in early]),
        'rms_model_sector_98_min': rms([r['o_minus_model_min'] for r in late]),
        'rms_fixed_sectors_5_32_min': rms([r['o_minus_fixed_min'] for r in early]),
        'rms_fixed_sector_98_min': rms([r['o_minus_fixed_min'] for r in late]),
        'eclipses': rows,
    }
    a, b, c = res['rms_model_sector_98_min'], res['rms_model_sectors_5_32_min'], res['rms_fixed_sector_98_min']
    res['passes'] = bool(a is not None and a < 3 * b and a < 0.5 * c)
    json.dump(res, open(os.path.join(CASE, 'data', 'compare.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'eclipses'}, indent=1))


if __name__ == '__main__':
    main()
