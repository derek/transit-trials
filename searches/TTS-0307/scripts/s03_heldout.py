#!/usr/bin/env python3
"""TTS-0307 step 3 (run once, last): the two held-out known answers, Kepler-1625b and Kepler-1708b.
    python s03_heldout.py <out_dir>
Arm A: the frozen fit on the real Kepler data against the star's own upside-down nulls. Arm B: the *claimed* moon planted on top
(Neptune-like density 0.25 of Earth's, 0.25 Hill radius, 60 draws). For Kepler-1708b a second planting uses the archive's planet
mass (1462 Earth masses) instead of the radius rule. Kepler-1708b's transit epoch is not in the archive: it is found here as the
deepest pair of dips one catalogue period apart (the planet's own dips; nothing about a moon)."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s01_fit_star as s7
import s01_star as s1

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
rows = pd.read_csv(os.path.join(HERE, '..', 'data', 'heldout_inputs.csv'))
for row in rows.itertuples():
    if not np.isfinite(row.koi_time0bk):
        t, f, _ = s7.load(row)
        P, dur = row.koi_period, row.koi_duration / 24.
        med = pd.Series(f).rolling(145, center=True, min_periods=30).median().to_numpy()
        r = f / med - 1
        best = (0, None)
        for t0 in np.arange(t.min(), t.min() + P, 0.02):
            d = []
            for x in (t0, t0 + P):
                m = np.abs(t - x) < dur / 2
                if m.sum() < 0.8 * dur / 0.0204: d = None; break
                d.append(r[m].mean())
            if d and max(d) < 0 and sum(d) < best[0]: best = (sum(d), t0)
        print(row.kepoi_name, 'epoch found BTJD', best[1], 'summed depth', best[0])
        row = row._replace(koi_time0bk=best[1] - s1.BKJD_TO_BTJD)
    scale = row.archive_mass_me / s1.mass_of(row.koi_ror * row.koi_srad * 109.076) if np.isfinite(row.archive_mass_me) else 1.0
    arms = ('A', 'C', 'B', 'BH') if scale != 1.0 else ('A', 'C', 'B')
    res = s7.run_star(row, out, n_b=60, moon_cells=[(row.claimed_moon_re, 0.25)], arms=arms, density=0.25, heavy=scale)
    res and print(row.kepoi_name, 'transits in span', res.get('n_transits_in_span'), 'heavy scale %.1f' % scale)
