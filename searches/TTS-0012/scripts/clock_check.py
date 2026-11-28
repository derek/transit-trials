"""Spacecraft-clock / pipeline time-stamp check. The fakes share the real time stamps, so they cannot
reveal a time-stamp error. Instead: for every planet with no timing signal (failed T1), take its O-C
residuals from a straight line, and average them per TESS sector across all planets. A clock error
would show as a sector-wide offset common to all stars."""
import sys, os, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ttvlib as T
D = '/mnt/project-files/discovery-tess-planets/ttv/data/'
sc = pd.read_csv(D + 'scores_real.csv'); quiet = set(sc[sc.first_fail == 'T1_null'].toi)
rows = []
for f in glob.glob(os.path.expanduser('~/ttv/results/*.json')):
    r = json.load(open(f))
    if r['toi'] not in quiet: continue
    d = pd.DataFrame(r['real']['times']); d = d[d.status == 'ok']
    if len(d) < 8: continue
    p, _, res, _ = T.linfit(d.epoch.values.astype(float), d.tc.values, d.err.values)
    for s, x, e in zip(d.sector, res, d.err): rows.append((r['toi'], s, x * 1440, e * 1440))
x = pd.DataFrame(rows, columns=['toi', 'sector', 'oc_min', 'err_min'])
x['w'] = 1 / x.err_min ** 2
g = x.groupby('sector').apply(lambda q: pd.Series(dict(n=len(q), n_planets=q.toi.nunique(),
        mean_oc_min=np.sum(q.oc_min * q.w) / q.w.sum(), err_min=1 / np.sqrt(q.w.sum())))).reset_index()
g['sig'] = g.mean_oc_min / g.err_min
g.to_csv(D + 'clock_check_per_sector.csv', index=False)
print(g.round(3).to_string())
print('max |mean O-C| per sector (min):', g.mean_oc_min.abs().max().round(3), ' max |sigma|:', g.sig.abs().max().round(2), ' sectors:', len(g))
