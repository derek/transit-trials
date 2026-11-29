#!/usr/bin/env python3
"""Does the star's light centre move during the eclipses of either pair? (TESS 2-minute data, sectors 32 and 98)

    python3 cases/TTC-0035/scripts/centroid.py      # writes data/centroid.json

In plain words: if the eclipses happened on a different, fainter star nearby, the middle of the light in
TESS's camera would shift towards the target during each eclipse. We compare the SPOC flux-weighted centroid
(columns mom_centr1/2, in pixels) inside each eclipse (within 1 hour of mid-eclipse) with the 6 hours either
side, for pair A's and pair B's eclipses separately, eclipses blended with the other pair's left out.
For scale: an eclipse 9% deep on the nearest catalogued neighbour (TESS magnitude 12.7, 141 arcseconds away,
images.json) would need that star to lose more than all of its light, so no neighbour in the catalogue can
make these eclipses; the centroid check covers fainter, closer stars that the catalogue might miss.
A pixel is 21 arcseconds.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
sys.path.insert(0, os.environ.get('LCCACHE_DIR', '/mnt/project-files/shared-data'))
import lccache as lc  # noqa: E402

PIX = 21.0


def main():
    d = lc.lightcurve(454140642, 'spoc2min').good()
    t = np.asarray(d['time']); sec = np.asarray(d['sector'])
    cx, cy = np.asarray(d['mom_centr1']), np.asarray(d['mom_centr2'])
    ecl = json.load(open(os.path.join(CASE, 'data', 'compare.json')))['eclipses']
    out = {}
    for pair in ('A', 'B'):
        shifts = []
        for e in ecl:
            if e['pair'] != pair or e['blended_with_other_pair'] or e['sector'] not in (32, 98) or e['err_min'] > 3:
                continue
            m = (sec == e['sector']) & np.isfinite(cx) & np.isfinite(cy)
            dt = t - e['btjd']
            inn = m & (np.abs(dt) < 1 / 24)
            out_ = m & (np.abs(dt) > 0.25) & (np.abs(dt) < 0.5)
            if inn.sum() < 10 or out_.sum() < 50:
                continue
            shifts.append([np.median(cx[inn]) - np.median(cx[out_]), np.median(cy[inn]) - np.median(cy[out_])])
        s = np.array(shifts) * PIX
        mean = s.mean(0); err = s.std(0, ddof=1) / np.sqrt(len(s))
        out[pair] = {'n_eclipses': len(s), 'shift_arcsec': [round(float(v), 3) for v in mean],
                     'error_arcsec': [round(float(v), 3) for v in err],
                     'shift_total_arcsec': round(float(np.hypot(*mean)), 3),
                     'sigma': round(float(np.hypot(*(mean / err))), 2)}
    out['what'] = 'Mean in-eclipse minus out-of-eclipse SPOC flux-weighted centroid (mom_centr1, mom_centr2), arcseconds (21 per pixel)'
    json.dump(out, open(os.path.join(CASE, 'data', 'centroid.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
