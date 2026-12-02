"""NASA's SPOC pipeline reported a second signal on this star, 31.625 d (TCE 1 in the Sectors 14-78 search, epoch BTJD
1693.07, 605 ppm, 4.3 h, model S/N 10.4; also in Sectors 14-50). List where its dips fall in the 2-minute data, measure
each one on its own (same method as per_dip_depths.py: local straight-line baseline, flagged points dropped), and say
which of them coincide with a TOI-1434.01 dip. Run from the repository root; writes timing/data/check_31d.json."""
import json, numpy as np
import transit.data as d
L = d.load(138588540, 'spoc2min')
t = np.asarray(L['t']); f = np.asarray(L['f']); q = np.asarray(L['q']); s = np.asarray(L['s'])
ok = np.isfinite(f) & (q == 0)
P2, E2, D2 = 31.6252, 1693.07, 4.277 / 24
P1, E1 = 29.871853, 1703.408327
rows = []
for m in range(int((t.min() - E2) / P2) - 1, int((t.max() - E2) / P2) + 2):
    tc = E2 + m * P2
    near = np.abs(t - tc) < 1.0
    if near.sum() < 50:
        continue
    inn = ok & (np.abs(t - tc) < D2 / 2 * 0.8)
    oot = ok & (np.abs(t - tc) > D2 / 2 * 1.3) & (np.abs(t - tc) < D2 / 2 * 1.3 + 0.6)
    n1 = round((tc - E1) / P1); d1 = (tc - (E1 + n1 * P1)) * 24
    r = dict(m=m, tc=round(tc, 3), sector=int(np.median(s[near])), hours_from_toi1434_dip=round(d1, 1), n_in=int(inn.sum()))
    if inn.sum() >= 20 and oot.sum() >= 100:
        c = np.polyfit(t[oot] - tc, f[oot], 1); rr = f / np.polyval(c, t - tc)
        dep = (1 - rr[inn].mean()) * 1e6; err = np.std(rr[oot]) * 1e6 / np.sqrt(inn.sum())
        r.update(depth_ppm=round(dep), err_ppm=round(err), snr=round(dep / err, 1))
    rows.append(r)
json.dump(dict(note=__doc__.split('\n')[0], P=P2, epoch=E2, rows=rows), open('searches/TTS-0138/timing/data/check_31d.json', 'w'), indent=1)
for r in rows: print(r)
