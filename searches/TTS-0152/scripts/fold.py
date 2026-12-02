"""Info only: for each star whose real run matched Gaia's period, fold the cleaned light curve (toolkit prep, same as
the search) at the orbit period and measure the mean dip at the found eclipse phase and half an orbit later, plus
the number of separate eclipses with data. Writes fold.csv."""
import numpy as np, pandas as pd
from multiprocessing import Pool
from transit import data, periodic
M = pd.read_csv('matches.csv'); M = M[~M.invert]
best = M.sort_values('sde', ascending=False).groupby('tic').first().reset_index()
def job(r):
    r = pd.Series(r)
    try:
        L = data.load(int(r.tic)); st = data.star(int(r.tic), gaia=False)
        t, f, sd, info = periodic.prep(L, star=st)
        Po = r.P * (2 if r.which == 'P/2' else 1); w = r.dur_h / 24 / 2
        out = dict(tic=r.tic, P_orbit=Po)
        for name, off in (('ecl1', 0.0), ('ecl2', 0.5)):
            ph = ((t - r.t0) / Po - off + 0.5) % 1 - 0.5
            inn = np.abs(ph * Po) < w; oot = (np.abs(ph * Po) > 2 * w) & (np.abs(ph * Po) < 6 * w)
            ev = np.unique(np.round((t[inn] - r.t0) / Po - off)) if inn.any() else []
            out[name + '_depth'] = float(np.median(f[oot]) - np.median(f[inn])) if inn.sum() > 3 and oot.sum() > 3 else np.nan
            out[name + '_n'] = len(ev)
        return out
    except Exception as e:
        return dict(tic=r.tic, error=f'{type(e).__name__}: {e}'[:200])
with Pool(3) as p: rows = p.map(job, best.to_dict("records"))
pd.DataFrame(rows).to_csv('fold.csv', index=False); print(pd.DataFrame(rows).to_string())
