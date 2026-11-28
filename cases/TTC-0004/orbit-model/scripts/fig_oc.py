"""Figure: eclipse timing (O-C) and impact parameter with the best gravity model. Usage: fig_oc.py params.json out.png"""
import os
import sys, json, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from dyn import *
W = os.environ.get('JIT_WORK', 'work') + '/out/'
p = np.array(json.load(open(sys.argv[1]))); p = p[0] if p.ndim > 1 else p
P = pd.read_csv(W + 'fit_data.csv'); S = pd.read_csv(W + 'fit_data_sec.csv')
REFP, REFT = 18.3197, 1332.6785 + 74 * 18.3197 - 74 * 18.3197
lin = lambda k: 1332.6785 + k * 18.3197
kk = np.arange(-20, 175); tp, bp = predict(p, kk - 74, dt=0.05); ts, _ = predict(p, kk - 74, dt=0.05, kind=np.array(['s'] * len(kk)))
off_s = np.median(S['T'] - lin(S.k))
fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.2, 1.6]))
ax[0].plot(tp, (tp - lin(kk)) * 1440, '-', c='C0', lw=1, label='gravity model, main eclipse')
ax[0].plot(ts, (ts - lin(kk) - off_s) * 1440, '-', c='C1', lw=1, alpha=.7, label='gravity model, second eclipse')
for src, m in (('spoc2min', 'o'), ('tess-spoc', 's'), ('qlp', '^')):
    w = P.src == src; ax[0].errorbar(P['T'][w], (P['T'][w] - lin(P.k[w])) * 1440, P.eT_use[w] * 1440, fmt=m, c='C0', ms=4, label='main eclipse (%s)' % src)
ax[0].errorbar(S['T'], (S['T'] - lin(S.k) - off_s) * 1440, S.eT_use * 1440, fmt='d', c='C1', ms=4, mfc='none', label='second eclipse')
ax[0].set_ylabel('eclipse early (-) / late (+), minutes'); ax[0].legend(fontsize=7, ncol=2)
tm, bm = predict(p, P.k.values - 74, dt=0.05)
ax[1].errorbar(P['T'], (P['T'] - tm) * 1440, P.eT_use * 1440, fmt='o', ms=3); ax[1].axhline(0, c='k', lw=.5); ax[1].set_ylabel('data - model\n(min)')
ax[2].plot(tp, p[12] * bp, '-', c='C2'); ax[2].errorbar(P['T'], P.b, P.eb_use, fmt='o', ms=3, c='C2'); ax[2].set_ylabel('impact parameter b\n(higher = shallower)')
ax[2].set_xlabel('time (BTJD = BJD - 2457000)')
for a in ax: a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=110)
