"""Step 5: the predict-the-future test. fit.py --before 3100 --tag holdout fits only the eclipses before
mid-2023 (TESS sectors up to 60), from scratch (its own grid of starting orbits; nothing from the full fit).
This script compares that fit's forecast for the 2023-2024 eclipses (sectors 73-86) with what TESS then saw.
Usage: holdout_eval.py waltz|beacon"""
from common import *
import pandas as pd
import ltte as L

s = star(sys.argv[1])
D = pd.read_csv(os.path.join(s['data'], 'eclipse_times.csv'))
H = json.load(open(os.path.join(s['data'], 'fit_holdout.json'))); cut = H['before']
Q = pd.read_csv(os.path.join(s['data'], 'posterior_holdout.csv')).values
later = D[D['T'] >= cut].copy()
n = later['cycle'].values; sec = (later['kind'] == 'second').values.astype(float); T = later['T'].values
pred = np.array([L.model(q, n, sec) for q in Q])                   # draws x eclipses (days)
r = (T[None, :] - pred) * L.DAY                                     # observed minus forecast, minutes
later['forecast_minus_observed_med'] = -np.median(r, 0)
lo, hi = np.percentile(r, [2.5, 97.5], 0)
jit = np.exp(np.median(Q[:, 8]))
later['inside_95'] = (lo - 2 * np.hypot(later['err'] * L.DAY, jit) <= 0) & (hi + 2 * np.hypot(later['err'] * L.DAY, jit) >= 0)
# per sector (main eclipses): forecast and observed offsets from the hold-out fit's own straight schedule
rows = []
for sc, g in later[later.kind == 'main'].groupby('sector'):
    i = g.index.map(lambda j: list(later.index).index(j))
    best = np.median(Q, 0)
    sched = L.schedule(best, g['cycle'].values, 0 * g['cycle'].values)
    obs = np.median((g['T'].values - sched) * L.DAY)
    fc = np.percentile([np.median((pred[k, i] - sched) * L.DAY) for k in range(len(Q))], [2.5, 50, 97.5])
    rows.append(dict(sector=int(sc), year=round(2014 + (g['T'].mean() + 2457000 - 2456658.5) / 365.25, 2), observed_min=float(obs),
                     forecast_min=float(fc[1]), forecast_95=[float(fc[0]), float(fc[2])], inside=bool(fc[0] <= obs <= fc[2])))
full = json.load(open(os.path.join(s['data'], 'fit_full.json')))
out = dict(cut_btjd=cut, n_fit=H['n'], n_forecast=len(later), fraction_inside_95=float(later['inside_95'].mean()),
           sectors=rows, sectors_inside=f"{sum(r['inside'] for r in rows)} of {len(rows)}",
           rms_forecast_minus_observed_min=float(np.sqrt(np.mean(np.median(r, 0) ** 2))),
           holdout_P2_days=H['post']['P2_days'], full_P2_days=full['post']['P2_days'],
           holdout_A_min=H['post']['A_min'], full_A_min=full['post']['A_min'], holdout_e=H['post']['e'], full_e=full['post']['e'])
dump(out, os.path.join(s['data'], 'holdout.json'))
print(json.dumps({k: v for k, v in out.items() if k != 'sectors'}, default=float, indent=0))
for r_ in rows: print(r_)
