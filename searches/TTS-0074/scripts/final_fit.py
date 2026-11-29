"""Final outer-orbit fits for the three strongest TTS-0074 triples (29 Nov 2026), after period_scan.py.

For each star: 41 trial periods within +-6% of the best scanned period, period held fixed at each
(fit_ltte.run_raw). The best is the answer; the period's error comes from where the scaled chi-square
rises by 1 (errors scaled so the best fit has chi2r = 1, as in the sweep). Pair masses: Irwin et al.
2018 for NLTT 51361 (0.430 + 0.152 Suns, from spectra), else the best three-star model of
data/light_check.json.  -> data/final_fit.json
"""
import json, numpy as np
from multiprocessing import Pool
import fit_ltte as f
_bq = f.brentq
def _safe_brentq(*a, **k):
    try: return _bq(*a, **k)
    except ValueError: return float('nan')   # third star heavier than 100 Suns at this trial period: no minimum mass
f.brentq = _safe_brentq
HERE = __file__.rsplit('/scripts/', 1)[0]
SCAN = json.load(open(f'{HERE}/data/period_scan.json'))
LC = json.load(open(f'{HERE}/data/light_check.json'))['stars']
M12 = {427240420: (0.582, 'Irwin et al. 2018 (spectra): 0.430 + 0.152 Suns')}
for t in (470124714, 418292424):
    b = LC[str(t)]['three_stars']; M12[t] = (round(b['m1'] + b['m2'], 3), 'best three-star model, data/light_check.json')
def one(a):
    t, P = a; r = f.run_raw(t, m12=M12[t][0], fixP=P); return t, P, r
if __name__ == '__main__':
    jobs = [(t, float(P)) for t in M12 for P in SCAN[str(t)]['best_grid_P'] * np.linspace(0.94, 1.06, 41)]
    with Pool(4) as p: res = p.map(one, jobs, chunksize=2)
    out = {}
    for t in M12:
        rr = sorted([r for r in res if r[0] == t], key=lambda r: r[1])
        P = np.array([r[1] for r in rr]); chi = np.array([r[2]['chi2r_scaled_from'] * (r[2]['n'] - 7) for r in rr])
        i = int(np.argmin(chi)); best = rr[i][2]; scale = chi[i] / (best['n'] - 7)
        d = (chi - chi[i]) / scale; inside = P[d <= 1.0]
        lo, hi = float(inside.min()), float(inside.max())
        if lo == P[0] or hi == P[-1]:
            note = 'period range reaches the edge of the fine grid: error is a lower limit'
        else:
            note = ''
        best.update(P2=float(P[i]), P2_lo=lo, P2_hi=hi, P2_err=float(max(P[i] - lo, hi - P[i], P[1] - P[0])), m12=M12[t][0], m12_source=M12[t][1], note=note)
        out[str(t)] = best
        print(t, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in best.items()})
    json.dump(out, open(f'{HERE}/data/final_fit.json', 'w'), indent=1)
