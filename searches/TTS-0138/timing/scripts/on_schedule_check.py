"""If the late dips in Sectors 21 and 41 were a separate object, TOI-1434.01 should also have dipped on its own
steady schedule in those sectors. Measure the light right at the scheduled time (the central +-0.64 h, which stays
clear of the late dip's start) against a straight-line baseline well outside both. Writes timing/data/on_schedule_check.json."""
import json, numpy as np
import transit.data as d
L = d.load(138588540, 'spoc2min')
t = np.asarray(L['t']); f = np.asarray(L['f']); q = np.asarray(L['q'])
ok = np.isfinite(f) & (q == 0)
T = json.load(open('searches/TTS-0138/timing/data/times.json'))['all_six']['times']
dur = 4.277 / 24; half = 0.3 * dur
rows = []
for x in T:
    tn, to = x['tc_nasa'], x['tc'][1]
    lo, hi = min(tn, to) - dur, max(tn, to) + dur
    inn = ok & (np.abs(t - tn) < half)
    oot = ok & (((t > lo - 0.5) & (t < lo)) | ((t > hi) & (t < hi + 0.5)))
    if inn.sum() < 10 or oot.sum() < 100:
        rows.append(dict(sector=x['sector'], note='not enough data')); continue
    c = np.polyfit(t[oot] - tn, f[oot], 1); rr = f / np.polyval(c, t - tn)
    dep = (1 - rr[inn].mean()) * 1e6; err = np.std(rr[oot]) * 1e6 / np.sqrt(inn.sum())
    rows.append(dict(sector=x['sector'], offset_min=round(x['offset_from_nasa_min'], 1), depth_at_schedule_ppm=round(dep), err_ppm=round(err)))
    print(rows[-1])
json.dump(dict(note=__doc__, rows=rows), open('searches/TTS-0138/timing/data/on_schedule_check.json', 'w'), indent=1)
