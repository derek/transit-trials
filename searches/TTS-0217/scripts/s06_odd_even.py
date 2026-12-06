"""Odd/even check redone the way TTS-0194 s07_eb.py did it (median inside a 0.076-d window at phase 0 and 0.5 of the
7.0608-d cycle, error = out-of-window scatter / sqrt(n)), twice on the same QLP curve: (a) as it is, (b) after
fitting out the neighbour's 1.6946-d light per sector (harmonics 3-6, eclipses masked; s02/s03 show the wave sits on
TIC 110106902, 109" away). Same period, epoch and window for both. Measures only."""
import json, numpy as np
t, f, s = np.load('data/lc.npy'); A = json.load(open('data/lc_analysis.json')); W = json.load(open('data/wave.json'))
P, T0, phs = A['P_ecl'], A['T0'], A['secondary_phase']; P4 = 4 * W['P_w']; Dw = 0.076
def Dm(tt): w = 2 * np.pi * tt / P4; return np.column_stack([np.ones_like(tt)] + [g(k * w) for k in range(3, 7) for g in (np.cos, np.sin)])
pp = ((t - T0) / P + 0.25) % 1 - 0.25; ecl = (np.abs(pp) < 0.02) | (np.abs(pp - phs) < 0.02)
clean = f.copy()
for q in np.unique(s):
    m = s == q; c, *_ = np.linalg.lstsq(Dm(t[m & ~ecl]), f[m & ~ecl], rcond=None); clean[m] = f[m] - Dm(t[m]) @ c + c[0]
out = {}
for lab, y in (('as_is', f), ('neighbour_light_removed', clean)):
    o = {}
    for nm, ph in (('primary', 0.0), ('secondary', phs)):
        d = np.abs(((t - T0) / P - ph + 0.5) % 1 - 0.5) * P < Dw / 2; oot = ~ecl
        o[nm] = dict(n=int(d.sum()), depth_ppm=float(-(np.median(y[d]) - np.median(y[oot])) * 1e6), err_ppm=float(np.std(y[oot]) / np.sqrt(d.sum()) * 1e6))
    o['diff_sigma'] = float((o['primary']['depth_ppm'] - o['secondary']['depth_ppm']) / np.hypot(o['primary']['err_ppm'], o['secondary']['err_ppm']))
    out[lab] = o; print(lab, json.dumps(o))
json.dump(out, open('data/odd_even.json', 'w'), indent=1)
