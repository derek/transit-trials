"""TIC 271924412: which outer period do the eclipse times prefer, without using Gaia?  (exploratory, written
after seeing that Gaia's light-travel delay alone explains little of the timing; reported as such.)

Every timed eclipse (main and second, data/sign_check/271924412.npz from s1_timing.py) is fitted with
zero points (main, second) + period x cycle + a 2-harmonic Fourier series at a trial outer period P2
(5 numbers: sin/cos of 2 pi t/P2 and of 4 pi t/P2). P2 is scanned from 30 to 1000 days (log grid, 4000 steps).
Because a dynamical (gravity-tug) timing curve for an eccentric outer orbit is not a pure sine, two harmonics
are allowed. The same scan run on the 12 sets of planted fake eclipses' times would be ideal, but those times are
not saved by s02; instead the scan is repeated with the eclipse times shuffled between sectors' calendar slots
(200 shuffles) to show how deep a valley noise and the sampling alone make.
    -> data/period_scan.json
"""
import os, json, numpy as np
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
z = np.load(os.path.join(C, 'data/sign_check/271924412.npz'))
T = np.concatenate([z['main_T'], z['second_T']]); sT = np.concatenate([z['main_sT'], z['second_sT']])
k = np.concatenate([z['main_k'], z['second_k'] + 0.5]); sec = np.concatenate([np.zeros(len(z['main_T'])), np.ones(len(z['second_T']))])
w = 1 / sT


def chi2(y, P2, nh=2):
    cols = [(sec == 0).astype(float), (sec == 1).astype(float), k]
    for h in range(1, nh + 1):
        cols += [np.sin(2 * np.pi * h * T / P2), np.cos(2 * np.pi * h * T / P2)]
    X = np.vstack(cols).T
    c, *_ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    return float(np.sum(((y - X @ c) * w) ** 2))


grid = np.exp(np.linspace(np.log(30), np.log(1000), 4000))
X0 = np.vstack([(sec == 0).astype(float), (sec == 1).astype(float), k]).T
c0, *_ = np.linalg.lstsq(X0 * w[:, None], T * w, rcond=None); chi_line = float(np.sum(((T - X0 @ c0) * w) ** 2))
ch = np.array([chi2(T, p) for p in grid])
best = float(grid[np.argmin(ch)])
# second-best valley outside +-10% of the best
far = np.abs(grid / best - 1) > 0.10
second = float(grid[far][np.argmin(ch[far])])
# refine the best valley and get a 1-sigma range from chi2 scaled to chi2r = 1 at the best fit
fine = np.linspace(best * 0.95, best * 1.05, 2001); chf = np.array([chi2(T, p) for p in fine])
dof = len(T) - 7; s2 = chf.min() / dof
ok = fine[(chf - chf.min()) / s2 < 1]
# shuffles: residuals about the line, permuted across eclipses, re-added to the line (keeps sampling + errors)
rng = np.random.default_rng(271924412)
res0 = T - X0 @ c0
shuf = []
for _ in range(200):
    y = X0 @ c0 + rng.permutation(res0)
    cs = np.array([chi2(y, p) for p in grid[::8]])
    shuf.append(float(1 - cs.min() / chi2(y, 1e9, nh=0)) if False else float(cs.min() / float(np.sum(((y - X0 @ np.linalg.lstsq(X0 * w[:, None], y * w, rcond=None)[0]) * w) ** 2))))
out = dict(n=len(T), chi2_line=chi_line, best_P2=best, best_P2_range=[float(ok.min()), float(ok.max())],
           chi2_best=float(ch.min()), chi2_ratio_best=float(ch.min() / chi_line),
           second_valley_P2=second, chi2_second=float(ch[far].min()), chi2_ratio_second=float(ch[far].min() / chi_line),
           chi2_at_gaia_P=chi2(T, 112.92134822455382), chi2_ratio_at_gaia_P=chi2(T, 112.92134822455382) / chi_line,
           shuffled_best_ratio_min=float(min(shuf)), shuffled_best_ratio_median=float(np.median(shuf)), n_shuffles=len(shuf),
           rms_line_min=float(np.std(T - X0 @ c0) * 1440), median_err_min=float(np.median(sT) * 1440),
           grid=[float(g) for g in grid[::10]], chi2_grid=[float(c) for c in ch[::10]])
json.dump(out, open(os.path.join(C, 'data/period_scan.json'), 'w'), indent=1)
print({k_: v for k_, v in out.items() if k_ not in ('grid', 'chi2_grid')})
