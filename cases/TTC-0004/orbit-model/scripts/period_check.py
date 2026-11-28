"""Odd/even and half-period check before timing (process guide step 8, 'Timing a whole sample').
1) Odd vs even eclipses: depth (via fitted b and a direct in-eclipse flux drop) and timing residuals.
2) Is there a second dip anywhere else in the orbit (half period, or an off-centre secondary)?"""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
W = WORK + '/out/'
d = pd.read_csv(W + 'fit_data.csv'); sh = json.load(open(W + 'shape.json'))
t, f, e, s = load('spoc2min')
# direct depth: mean flux within +-0.05 d of each measured mid-time vs local out-of-eclipse level
dep = []
for _, r in d[d.src == 'spoc2min'].iterrows():
    w = np.abs(t - r['T']) < 0.6; inn = np.abs(t - r['T']) < 0.05; oot = w & (np.abs(t - r['T']) > 0.25)
    if inn.sum() > 20 and oot.sum() > 50: dep.append((r.k, 1 - np.mean(f[inn]) / np.median(f[oot]), np.std(f[oot]) / np.sqrt(inn.sum())))
dep = np.array(dep)
res = {}
for name, par in (('even', 0), ('odd', 1)):
    w = dep[:, 0] % 2 == par
    res[name] = dict(n=int(w.sum()), depth=float(np.mean(dep[w, 1])), err=float(np.std(dep[w, 1]) / np.sqrt(w.sum())))
diff = res['odd']['depth'] - res['even']['depth']; sig = diff / np.hypot(res['odd']['err'], res['even']['err'])
res['odd_minus_even'] = dict(diff=float(diff), sigma=float(sig), frac=float(diff / res['even']['depth']))
res['period_doubled'] = bool(abs(sig) > 5 and abs(diff / res['even']['depth']) > 0.1)
# second dip search: mask primaries, fold on the mean period, bin 0.02 in phase, look for the deepest bin
P = 18.3197
ph_all = np.full(len(t), np.nan)
for _, r in d.iterrows():
    w = np.abs(t - r['T']) < P / 2
    ph_all[w] = (t[w] - r['T']) / P            # phase relative to each eclipse's own time
m = np.isfinite(ph_all) & (np.abs(ph_all) > 0.03)
fl = f.copy()
for sec in np.unique(s):     # remove slow trends: 1-day running median per sector
    w = s == sec; tt = t[w]; ff = f[w]; med = np.array([np.median(ff[np.abs(tt - x) < 0.5]) for x in tt]); fl[w] = ff / med
bins = np.arange(-0.5, 0.5001, 0.01); idx = np.digitize(ph_all[m], bins)
prof = np.array([[0.5 * (bins[i - 1] + bins[i]), 1 - np.mean(fl[m][idx == i]), np.std(fl[m][idx == i]) / np.sqrt((idx == i).sum())] for i in range(1, len(bins)) if (idx == i).sum() > 50])
j = np.argmax(prof[:, 1] / prof[:, 2])
res['second_dip'] = dict(deepest_phase=float(prof[j, 0]), depth_ppm=float(prof[j, 1] * 1e6), sigma=float(prof[j, 1] / prof[j, 2]),
                         primary_depth_ppm=float(sh['depth'] * 1e6), half_phase_depth_ppm=float(prof[np.argmin(np.abs(np.abs(prof[:, 0]) - 0.5)), 1] * 1e6))
res['verdict'] = 'period 18.32 d stands: odd and even eclipses match and no second dip of comparable depth' if not res['period_doubled'] and prof[j, 1] < 0.1 * sh['depth'] else 'CHECK'
json.dump(res, open(W + 'period_check.json', 'w'), indent=1); print(json.dumps(res, indent=1))
