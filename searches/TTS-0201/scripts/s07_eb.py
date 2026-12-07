"""Odd/even and half-cycle (secondary) check at P and 2P for each star that dips: best phase at P with the given
duration, depth of odd vs even cycles, depth at phase 0.5; then at 2P the two half-cycle dips A and B.
Usage: s07_eb.py TIC P DUR_DAYS"""
import sys, numpy as np
sys.path.insert(0, 'scripts')
from transit import periodic, data
import s02_search as S
tic, P, D = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
L, src = S.load(tic); st = data.star(tic, gaia=False)
t, f, sd, info = periodic.prep(L, invert=False, star=st)
best = None
for PP in P * (1 + np.linspace(-0.001, 0.001, 21)):
    for c in np.linspace(0, PP, 400, endpoint=False):
        d = np.abs(((t - c) / PP + 0.5) % 1 - 0.5) * PP < D / 2
        if d.sum() < 10: continue
        s = (1 - np.median(f[d])) / (np.std(f[~d]) / np.sqrt(d.sum()))
        if best is None or s > best[0]: best = (s, PP, c)
s, P, c = best; print(f'TIC {tic} {src} best P {P:.5f} snr {s:.1f} n_pts {len(t)}')
def dep(m): return (1 - np.median(f[m])) * 1e6, np.std(f) / np.sqrt(max(m.sum(), 1)) * 1e6
n = np.round((t - c) / P).astype(int); intr = np.abs((t - c) - n * P) < D / 2
o, oe = dep(intr & (n % 2 == 1)); e, ee = dep(intr & (n % 2 == 0))
print(f'odd {o:.0f}+-{oe:.0f}  even {e:.0f}+-{ee:.0f}  diff {abs(o-e)/np.hypot(oe,ee):.1f} sigma; events {len(set(n[intr]))}')
sec = np.abs(((t - c) / P - 0.5 + 0.5) % 1 - 0.5) * P < D / 2
s2, s2e = dep(sec); print(f'phase 0.5 at P: {s2:.0f}+-{s2e:.0f} ppm ({s2/s2e:.1f} sigma)')
for nm, ph in (('2P phase 0', 0), ('2P phase 0.5', 0.5)):
    m = np.abs(((t - c) / (2 * P) - ph + 0.5) % 1 - 0.5) * 2 * P < D / 2; a, ae = dep(m); print(f'{nm}: {a:.0f}+-{ae:.0f} ppm')
for nm, ph in (('2P phase 0.25', 0.25), ('2P phase 0.75', 0.75)):
    m = np.abs(((t - c) / (2 * P) - ph + 0.5) % 1 - 0.5) * 2 * P < D / 2; a, ae = dep(m); print(f'{nm}: {a:.0f}+-{ae:.0f} ppm')
