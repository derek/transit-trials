"""Global eclipse shape from the 2-minute data: stack eclipses at their retest times, fit k, a/R*, b."""
import os
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common import *
from scipy.optimize import least_squares
t, f, e, s = load('spoc2min')
old = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../searches/TTS-0002/stellar-retest-2026-11-26/data/eclipse_times_TIC167208380_pri.csv'))
X, Y, E = [], [], []
for T in old['T']:
    w = np.abs(t - T) < 0.6
    if w.sum() < 300: continue
    o = np.abs(t[w] - T) > 0.3
    c = np.polyfit(t[w][o] - T, f[w][o], 1)
    X.append(t[w] - T); Y.append(f[w] / np.polyval(c, t[w] - T)); E.append(e[w])
X, Y, E = map(np.concatenate, (X, Y, E))
def r(p): return (tmodel(X, 0., p[0], p[1], p[2]) - Y) / E
best = None
for b0 in [0.6, 0.9, 1.0, 1.1]:
    q = least_squares(r, [0.25, 25., b0], bounds=([0.05, 5, 0], [0.6, 80, 1.6]))
    if best is None or q.cost < best.cost: best = q
k, ars, b = best.x
m = tmodel(X, 0., k, ars, b)
inn = m < 1
T14 = np.ptp(X[inn])
print(dict(k=k, ars=ars, b=b, chi2r=2 * best.cost / (len(X) - 3), depth=1 - m.min(), T14_h=T14 * 24))
json.dump(dict(k=k, ars=ars, b=b, T14=T14, depth=1 - m.min()), open(WORK + '/out/shape.json', 'w'), indent=1)
