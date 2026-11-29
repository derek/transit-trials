"""Step 8: the timing figure and the forecast of future eclipse times.
figures/timing_model.png: how early or late each eclipse came against a fixed schedule (sector medians with their
spread), the model with its 95% band from the sampled fits, and what is left over.
data/forecast_timing.csv: the model's offset (minutes, against the fitted schedule) every 0.25 year to 2030, with
its 95% range. Usage: figs.py waltz|beacon"""
from common import *
import pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import ltte as L

s = star(sys.argv[1])
D = pd.read_csv(os.path.join(s['data'], 'eclipse_times.csv'))
F = json.load(open(os.path.join(s['data'], 'fit_full.json')))
Q = pd.read_csv(os.path.join(s['data'], 'posterior_full.csv')).values
best = np.array([F['best'][k] for k in L.NAMES[:8]] + [0.0])
n = D['cycle'].values; sec = (D['kind'] == 'second').values.astype(float); T = D['T'].values
sched = L.schedule(best, n, sec); oc = (T - sched) * L.DAY; res = L.resid_min(best, n, sec, T)
def yr(t): return 2014 + (np.asarray(t) + 2457000 - 2456658.5) / 365.25
tt = np.linspace(T.min() - 400, 2462502.5 - 2457000, 1500)          # to 2030.0
curves = np.array([L.ltte_min(q, tt) - L.ltte_min(q, tt[:1]) * 0 for q in Q[::4]])
# each draw has its own schedule; show offsets against the best fit's schedule
nn = (tt - best[0]) / best[1]
curves = np.array([(L.schedule(q, nn, 0) + L.ltte_min(q, L.schedule(q, nn, 0)) / L.DAY - L.schedule(best, nn, 0)) * L.DAY for q in Q[::4]])
lo, med, hi = np.percentile(curves, [2.5, 50, 97.5], 0)
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
for kind, col in (('main', '#1f77b4'), ('second', '#ff7f0e')):
    k = D['kind'].values == kind
    ax[0].plot(yr(T[k]), oc[k], '.', ms=2, color=col, alpha=0.25)
    g = pd.DataFrame(dict(sec=D['sector'][k], y=yr(T[k]), oc=oc[k], r=res[k])).groupby('sec').median()
    ax[0].plot(g['y'], g['oc'], 'o', ms=5, color=col, mec='k', mew=0.5, label=f'{kind} eclipses (sector medians)')
    ax[1].plot(g['y'], g['r'], 'o', ms=4, color=col, mec='k', mew=0.5)
ax[0].fill_between(yr(tt), lo, hi, color='0.6', alpha=0.4, lw=0, label='model, 95% range')
ax[0].plot(yr(tt), med, 'k-', lw=1)
ax[0].axvline(yr(T.max()), color='0.5', ls=':', lw=1); ax[0].text(yr(T.max()) + 0.05, 0.95, 'forecast', fontsize=8, color='0.4', transform=ax[0].get_xaxis_transform())
ax[0].set_ylabel('minutes late (+) or early (-)'); ax[0].legend(fontsize=8, loc='lower left')
ax[0].set_ylim(np.percentile(oc, 0.5) - 3, np.percentile(oc, 99.5) + 3)
ax[1].axhline(0, color='k', lw=0.8); ax[1].set_ylabel('left over (min)'); ax[1].set_xlabel('year')
ax[0].set_title(f"{s['name']} (TIC {s['tic']}): eclipse timing and the third-star orbit ({F['post']['P2_years'][2]:.2f} years)")
fig.tight_layout(); fig.savefig(os.path.join(s['figs'], 'timing_model.png'), dpi=110)
qy = np.arange(2025.0, 2030.01, 0.25); tq = (qy - 2014) * 365.25 + 2456658.5 - 2457000
nq = (tq - best[0]) / best[1]
cq = np.array([(L.schedule(q, nq, 0) + L.ltte_min(q, L.schedule(q, nq, 0)) / L.DAY - L.schedule(best, nq, 0)) * L.DAY for q in Q])
pd.DataFrame(dict(year=qy, btjd=np.round(tq, 2), offset_min=np.round(np.median(cq, 0), 2), lo95=np.round(np.percentile(cq, 2.5, 0), 2),
                  hi95=np.round(np.percentile(cq, 97.5, 0), 2))).to_csv(os.path.join(s['data'], 'forecast_timing.csv'), index=False)
dump(dict(schedule=dict(T0_btjd=best[0], P_days=best[1], second_offset_days=best[2]), note='offsets in forecast_timing.csv are against this schedule (main eclipses)'),
     os.path.join(s['data'], 'forecast_schedule.json'))
print(pd.read_csv(os.path.join(s['data'], 'forecast_timing.csv')).to_string())
