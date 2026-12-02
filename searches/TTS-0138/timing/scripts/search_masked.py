"""Look for a second planet's own dips: TOI-1434.01's six dips are blanked out (+-0.4 d round each dip, at the time
the dip was seen: NASA's schedule for Sectors 14, 15, 48, 75; 4.3 h and 2.9 h later for Sectors 21 and 41), then the
unchanged DIPLO 0.2.0 search (periodic.search, 0.5-400 d, both scores) runs on what is left, and on the same light
curve upside down for this star's own chance level. Same blanking for both. Run from the repository root; writes
timing/data/search_masked.json."""
import json, numpy as np
import transit.data as d, transit.periodic as periodic
TIC = 138588540
P, T0 = 29.871853, 1703.408327
seen = {0: 0.0, 1: 0.0, 6: 4.3 / 24, 24: 2.9 / 24, 31: 0.0, 55: 0.0}
L = d.load(TIC); st = d.star(TIC)
t = np.asarray(L['t'])
blank = np.zeros(len(t), bool)
for n, sh in seen.items():
    blank |= np.abs(t - (T0 + n * P + sh)) < 0.4
L2 = dict(L); L2['f'] = np.where(blank, np.nan, np.asarray(L['f'], float))
out = dict(note=__doc__.split('\n')[0], blanked_points=int(blank.sum()))
for inv in (False, True):
    r = periodic.search(L2, star=st, invert=inv)
    peaks = sorted(r.get('peaks', []), key=lambda p: -p['sde'])
    out['inverted' if inv else 'real'] = [dict(P=p['P'], sde=p['sde'], mode=p.get('mode'), depth_ppm=1e6 * (p.get('depth') or 0),
                                              t0=p.get('t0'), dur_h=24 * (p.get('dur') or 0)) for p in peaks]
json.dump(out, open('searches/TTS-0138/timing/data/search_masked.json', 'w'), indent=1, default=float)
for k in ('real', 'inverted'):
    print(k); [print('  P %.4f SDE %.1f %s depth %.0f' % (p['P'], p['sde'], p['mode'], p['depth_ppm'])) for p in out[k][:8]]
