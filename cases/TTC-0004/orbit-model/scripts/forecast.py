"""Gaia DR4 (and later) forecasts from posterior samples of the three-star fit.
Usage: forecast.py SAMPLES.npy OUT.json   (SAMPLES: array (n, 13))"""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dyn import *
from analyze import track, mutual_inclination, GOST, DR4_SPAN, AU_KMS
from common import tmodel
from light import beta3
SH = json.load(open(os.environ.get('JIT_WORK', 'work') + '/out/shape.json'))
def depth_of_b(b):
    return 1 - tmodel(np.array([0.]), 0., SH['k'], SH['ars'], float(b))[0]
def btjd_to_date(t):
    import datetime as dt
    return (dt.datetime(2014, 12, 8, 12) + dt.timedelta(days=float(t))).strftime('%Y-%m-%d')   # BTJD 0 = JD 2457000 = 2014-12-08 12:00
def pct(x, q=(2.5, 50, 97.5)): return [float(v) for v in np.percentile(x, q)]
S = np.load(sys.argv[1]); rng = np.random.default_rng(3)
plx = rng.normal(1.482, 0.016, len(S))
g = pd.read_csv(GOST, skipinitialspace=True); g = g[g['Target'] == 'TTC-0004']
tl = np.sort(g['ObservationTimeAtBarycentre[BarycentricJulianDateInTCB]'].values - 2457000 - 18.6 / 86400)
tl = tl[(tl >= DR4_SPAN[0]) & (tl <= DR4_SPAN[1])]
rows = []; inside = np.zeros((len(S), len(tl)), bool); depth_at = np.zeros((len(S), len(tl)))
fut_k = np.arange(149, 216) - 74; fut_t = np.zeros((len(S), len(fut_k))); fut_b = np.zeros_like(fut_t)
T14 = SH['T14']
for j, p in enumerate(S):
    d = dict(zip(NAMES, p)); mt = M1 + M2 + d['m3']; e2 = d['h2'] ** 2 + d['k2'] ** 2
    a2 = (G * mt * (d['P2'] / 2 / np.pi) ** 2) ** (1 / 3); a12 = a2 * d['m3'] / mt
    phi, o2 = mutual_inclination(p)
    tt = np.linspace(DR4_SPAN[0], DR4_SPAN[1], 400); _, tr = track(p, tt, dt=0.1)
    K = (tr[:, 2].max() - tr[:, 2].min()) / 2
    # periastron of the outer orbit inside the DR4 span, and the next ones
    tp = d['Tp2'] + d['P2'] * np.arange(-3, 4)
    # eclipses during the DR4 span: nearest predicted main eclipse to each Gaia look
    ks = np.arange(np.floor((DR4_SPAN[0] - d['Tc1']) / d['P1']) - 1, np.ceil((DR4_SPAN[1] - d['Tc1']) / d['P1']) + 2).astype(int)
    te, be = predict(p, ks, dt=0.1)
    if te is None: continue
    idx = np.searchsorted(te, tl).clip(1, len(te) - 1); near = np.where(np.abs(tl - te[idx - 1]) < np.abs(tl - te[idx]), idx - 1, idx)
    off = tl - te[near]; bb = p[12] * be[near]
    inside[j] = np.abs(off) < 0.5 * T14 * 0.8      # comfortably inside (80% of the half-width; b changes the width a little)
    depth_at[j] = np.where(inside[j], [depth_of_b(x) for x in bb], 0)
    ft, fb = predict(p, fut_k, dt=0.1); fut_t[j] = ft; fut_b[j] = p[12] * fb
    b3 = beta3(d['m3'], rng, plx[j])
    rows.append(dict(P2=d['P2'], e2=e2, m3=d['m3'], a12=a12, beta3=b3, alpha_star_only=a12 * plx[j], alpha=(a12 - a2 * b3) * plx[j], i2=np.degrees(o2.inc), mutual=phi, K=K,
                     Tp2=float(tp[np.argmin(np.abs(tp - 2400))]), Tp2_next=float(tp[tp > 4060].min()), omega2=float(np.degrees(o2.omega) % 360)))
R = pd.DataFrame(rows)
out = {k: pct(R[k]) for k in R.columns}
out['n_samples'] = int(len(R))
out['Tp2_dates'] = [btjd_to_date(x) for x in out['Tp2']]; out['Tp2_next_dates'] = [btjd_to_date(x) for x in out['Tp2_next']]
pin = inside.mean(0)
looks = pd.DataFrame(dict(btjd=tl, date=[btjd_to_date(x) for x in tl], p_inside=pin, depth_med=np.median(np.where(inside, depth_at, np.nan), 0)))
out['snapshots_sure_inside'] = looks[looks.p_inside >= 0.975].to_dict('records')
out['snapshots_maybe_inside'] = int(((looks.p_inside > 0.025) & (looks.p_inside < 0.975)).sum())
out['n_looks_dr4'] = int(len(tl))
ft = pd.DataFrame(dict(k=fut_k + 74, t_med=np.median(fut_t, 0), t_lo=np.percentile(fut_t, 2.5, 0), t_hi=np.percentile(fut_t, 97.5, 0),
                       b_med=np.median(fut_b, 0), depth_med=[depth_of_b(x) for x in np.median(fut_b, 0)]))
ft['date'] = [btjd_to_date(x) for x in ft.t_med]; ft['halfrange_min'] = (ft.t_hi - ft.t_lo) / 2 * 1440
ft.to_csv(sys.argv[2].replace('.json', '_eclipses_2026_2029.csv'), index=False)
looks.to_csv(sys.argv[2].replace('.json', '_gaia_looks.csv'), index=False)
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if k != 'snapshots_sure_inside'}, indent=1, default=float))
print('sure-inside snapshots:', len(out['snapshots_sure_inside']))
for r in out['snapshots_sure_inside']: print(r)
print(ft.to_string())
