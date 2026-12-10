"""TTS-0293 step 2: a Keplerian (slow, eccentric) orbit in the per-visit velocities, then the fast period on what is left.
Grid P 400-8000 d (400 log steps) x e 0-0.95 (20) x Tp (24), linear gamma,K cos w,K sin w; best 6 refined with least squares.
Same visits as step 1. Output data/kepler.json + the best curve."""
import json, csv, numpy as np
from scipy.optimize import least_squares
from kep import *
SID = '1937497512876953472'
rows = [r for r in csv.DictReader(open(f'../TTS-0290/data/rv/{SID}.csv')) if r['rv_validity_flag'] == 'True' and r['outlier_status'] == '0' and r['radial_velocity'] not in ('None', 'nan', '')]
t = np.array([float(r['obs_time_rv']) for r in rows]); y = np.array([float(r['radial_velocity']) for r in rows]); e_ = np.array([float(r['radial_velocity_error']) for r in rows])
o = np.argsort(t); t, y, e_ = t[o], y[o], e_[o]; w = 1 / e_ ** 2; n = len(t)
Ps = np.exp(np.linspace(np.log(400), np.log(8000), 400)); es = np.linspace(0, .95, 20)
best = []
for P in Ps:
    bP = (1e99,)
    for e in es:
        for Tp in t.min() + P * np.arange(24) / 24:
            b, fit, c = fit_lin(t, y, w, P, e, Tp)
            if c < bP[0]: bP = (c, P, e, Tp)
    best.append(bP)
best.sort(); prof = sorted(best[:])  # profile over P: best per P already
def resid(p):
    P, e, Tp = p; b, fit, c = fit_lin(t, y, w, P, min(max(e, 0), .97), Tp); return (y - fit) * np.sqrt(w)
refined = []
for c, P, e, Tp in best[:12]:
    try:
        r = least_squares(resid, [P, e, Tp], bounds=([300, 0, t.min() - 9000], [20000, .97, t.max() + 9000]))
        refined.append((2 * r.cost, *r.x))
    except Exception as ex: pass
refined.sort(); out = []
for c, P, e, Tp in refined[:6]:
    b, fit, cc = fit_lin(t, y, w, P, e, Tp); K = float(np.hypot(b[1], b[2]))
    out.append(dict(chi2=round(cc, 1), dof=int(n - 6), P=round(P, 1), e=round(e, 3), Tp=round(Tp, 1), K_kms=round(K, 2), gamma=round(float(b[0]), 2), rms=round(float(np.std(y - fit)), 2)))
# profile of chi2 against P (min over e,Tp)
prof = [(round(float(P), 1), round(c, 1)) for c, P, e, Tp in sorted(best, key=lambda z: z[1])]
json.dump(dict(n=int(n), best=out, profile=prof), open('data/kepler.json', 'w'), indent=1)
for o_ in out: print(o_)
print('profile minima (P, chi2):'); 
pr = np.array(prof)
loc = [i for i in range(1, len(pr) - 1) if pr[i, 1] < pr[i - 1, 1] and pr[i, 1] < pr[i + 1, 1]]
for i in sorted(loc, key=lambda i: pr[i, 1])[:8]: print(pr[i])
