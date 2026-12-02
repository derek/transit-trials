"""Could the two late, shifted dips (Sectors 21 and 41) belong to a separate object on its own steady schedule,
rather than being TOI-1434.01's dips arriving late? Two dips 537.6 days apart fit any period 537.6/k. For every k
from 1 to 60 (periods 537.6 down to 9.0 days) this lists where that object's other dips would fall in the 2-minute
data and measures each one (same method as check_31d.py). A period is ruled out when a dip it predicts is
missing: measured depth below half the depth seen in Sectors 21 and 41 (about 760 ppm) and at least 5 error bars below it.
Run from the repository root; writes timing/data/two_objects.json."""
import json, numpy as np
import transit.data as d
L = d.load(138588540, 'spoc2min')
t = np.asarray(L['t']); f = np.asarray(L['f']); q = np.asarray(L['q']); s = np.asarray(L['s'])
ok = np.isfinite(f) & (q == 0)
T = {x['sector']: x['tc'][1] for x in json.load(open('searches/TTS-0138/timing/data/times.json'))['all_six']['times']}
t21, t41 = T[21], T[41]
dur = 4.277 / 24
ref_depth = (836 + 681) / 2
def measure(tc):
    inn = ok & (np.abs(t - tc) < dur / 2 * 0.8)
    oot = ok & (np.abs(t - tc) > dur / 2 * 1.3) & (np.abs(t - tc) < dur / 2 * 1.3 + 0.6)
    if inn.sum() < 20 or oot.sum() < 100:
        return None
    c = np.polyfit(t[oot] - tc, f[oot], 1); rr = f / np.polyval(c, t - tc)
    dep = (1 - rr[inn].mean()) * 1e6; err = np.std(rr[oot]) * 1e6 / np.sqrt(inn.sum())
    return dict(tc=round(float(tc), 3), sector=int(np.median(s[np.abs(t - tc) < 1])), depth_ppm=round(float(dep)), err_ppm=round(float(err)))
rows = []
for k in range(1, 61):
    P = (t41 - t21) / k
    m0, m1 = int(np.floor((t.min() - t21) / P)) - 1, int(np.ceil((t.max() - t21) / P)) + 1
    meas = []
    for m in range(m0, m1 + 1):
        tc = t21 + m * P
        if abs(tc - t21) < 0.5 or abs(tc - t41) < 0.5:
            continue
        r = measure(tc)
        if r:
            r['missing'] = bool(r['depth_ppm'] < ref_depth / 2 and (ref_depth - r['depth_ppm']) / r['err_ppm'] >= 5)
            meas.append(r)
    nmiss = sum(r['missing'] for r in meas)
    rows.append(dict(k=k, period_d=round(P, 4), other_dips_in_data=len(meas), missing=nmiss,
                     ruled_out=nmiss > 0, dips=meas))
    print(k, round(P, 3), len(meas), nmiss)
allowed = [r['period_d'] for r in rows if not r['ruled_out']]
json.dump(dict(note=__doc__, t21=t21, t41=t41, ref_depth_ppm=ref_depth, rows=rows, allowed_periods_d=allowed),
          open('searches/TTS-0138/timing/data/two_objects.json', 'w'), indent=1)
print('allowed', allowed)
