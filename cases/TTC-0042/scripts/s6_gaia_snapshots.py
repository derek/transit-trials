"""Do Gaia DR4's own brightness snapshots of this source show the eclipses?  Gaia separates stars about
0.4 arcseconds apart (TESS pixels are 21"), so dimming in Gaia's snapshots puts the eclipses on this Gaia source.
Snapshots (gaia_dr4/epoch_photometry.csv, ESA DataLink EPOCH_PHOTOMETRY, Gaia DR4, all rows) folded on the
TESS schedule: a straight line through the timed main eclipses (data/sign_check/271924412.npz), second eclipse
at the measured phase (data/timing.json). In-eclipse = within 40% of the eclipse length of either eclipse's
middle (as in the wave-2 Gaia checks of Tandem, Pendulum and Cinder); out = more than one eclipse length away
from both. Eclipse length 4.78 h (Prsa et al. 2022 width). Not a written-in-advance prediction: a measurement.
Gaia times: TCB days from J2010.0 -> BTJD as in wave2/scripts/p2_fold.py. The +-13-minute timing swing is
small against the 1.9-hour in-eclipse window.  -> data/gaia_snapshots.json"""
import os, json, numpy as np, pandas as pd
C = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
E = pd.read_csv(os.path.join(C, 'gaia_dr4/epoch_photometry.csv'))
n_all = len(E)
E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
r = json.load(open(os.path.join(C, 'data/timing.json')))
z = np.load(os.path.join(C, 'data/sign_check/271924412.npz'))
P, t0 = np.polyfit(z['main_k'], z['main_T'], 1)
sp = r['secondary_phase']; T14 = r['dur_h'] / 24
t = E.g_obs_time.values + 2455197.5 - 18.6 / 86400 - 2457000
f = E.g_flux.values
out = {}
dts = {}
for name, off in (('main', 0.0), ('second', sp)):
    ph = ((t - t0) / P - off + 0.5) % 1 - 0.5
    dts[name] = ph * P
far = (np.abs(dts['main']) > T14) & (np.abs(dts['second']) > T14)
ref = np.median(f[far]); rel = 1 - f / ref
sc = 1.4826 * np.median(np.abs(rel[far] - np.median(rel[far])))
for name in ('main', 'second', 'both'):
    inn = (np.abs(dts['main']) < 0.4 * T14) | (np.abs(dts['second']) < 0.4 * T14) if name == 'both' else np.abs(dts[name]) < 0.4 * T14
    d = dict(n_in=int(inn.sum()))
    if inn.sum():
        m = float(rel[inn].mean()); er = float(max(np.std(rel[inn], ddof=1) / np.sqrt(inn.sum()) if inn.sum() > 1 else sc, sc / np.sqrt(inn.sum())))
        d.update(depth_mean=m, depth_err=er, sigma=m / er, depths=[round(float(x), 4) for x in rel[inn]],
                 btjd=[round(float(x), 3) for x in t[inn]])
    out[name] = d
res = dict(n_rows=int(n_all), n_good=int(len(f)), n_out=int(far.sum()), out_scatter=float(sc), P=float(P), t0=float(t0),
           second_phase=sp, T14_d=T14, span_btjd=[float(t.min()), float(t.max())], tess_depths=[r['primary_depth'], r['secondary_depth']], **out)
json.dump(res, open(os.path.join(C, 'data/gaia_snapshots.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items()}, indent=1)[:2500])
