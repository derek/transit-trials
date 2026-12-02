"""How small a second planet could the masked search (search_masked.py) have missed? Plant box-shaped fake dips of a
given depth and length at a few periods typical of planets that cause large timing shifts (about 20, 45 and 60 d, plus
15 d), into the same blanked light curve, rerun the same search, and count a fake as found if a peak within 1% of its
period (or half/double) beats this star's own upside-down level from search_masked.json (the highest inverted peak).
Depths for 1.5 and 2.5 Earth radii on a 0.73 solar-radius star. Few trials: a rough guide, not a completeness map.
Run from the repository root; writes timing/data/inject_masked.json."""
import json, numpy as np
import transit.data as d, transit.periodic as periodic
TIC = 138588540
P1, T1 = 29.871853, 1703.408327
seen = {0: 0.0, 1: 0.0, 6: 4.3 / 24, 24: 2.9 / 24, 31: 0.0, 55: 0.0}
L = d.load(TIC); st = d.star(TIC)
t = np.asarray(L['t']); f0 = np.asarray(L['f'], float)
blank = np.zeros(len(t), bool)
for n, sh in seen.items():
    blank |= np.abs(t - (T1 + n * P1 + sh)) < 0.4
prev = json.load(open('searches/TTS-0138/timing/data/search_masked.json'))
level = max(p['sde'] for p in prev['inverted'])
rng = np.random.default_rng(7)
Rs = 0.733 * 109.08
rows = []
for Rp in (1.5, 2.5):
    depth = (Rp / Rs) ** 2
    for P in (14.9, 19.9, 44.8, 59.7):
        t0 = t.min() + rng.uniform(0, P)
        dur = 4.7 / 24 * (P / P1) ** (1 / 3)
        inj = np.abs((((t - t0) / P + 0.5) % 1 - 0.5) * P) < dur / 2
        L2 = dict(L); L2['f'] = np.where(blank, np.nan, f0 * np.where(inj, 1 - depth, 1.0))
        r = periodic.search(L2, star=st)
        best = 0.0
        for p in r.get('peaks', []):
            for m in (0.5, 1, 2):
                if abs(p['P'] / (P * m) - 1) < 0.01:
                    best = max(best, p['sde'])
        n_in = int(len(set(np.round((t[inj & ~blank] - t0) / P))))
        rows.append(dict(Rp=Rp, depth_ppm=depth * 1e6, P=P, dips_in_data=n_in, sde=best, found=bool(best > level)))
        print(rows[-1], flush=True)
json.dump(dict(note=__doc__.split('\n')[0], level=level, rows=rows), open('searches/TTS-0138/timing/data/inject_masked.json', 'w'), indent=1)
