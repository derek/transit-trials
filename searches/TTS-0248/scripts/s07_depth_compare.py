"""TTS-0248 step 7: why does the dip depth differ between pipelines (TTS-0200: 3,982 ppm on MIT QLP; DIPLO's own light curve built
from the TESS images: 7,101 ppm box depth, 6,142 ppm in the vet record; the outside project's 5,750 ppm)? Same ephemeris (P 8.14344,
t0 BTJD 1551.876, 3.87 h), same method on each curve: for every dip, the median flux inside the middle 80% of the dip minus a straight line
fitted to the data 0.5-1.5 durations either side, then the median over dips with a bootstrap range. Raw (unflattened) fluxes; no gate depends on it."""
import json, sys, numpy as np, pandas as pd
import lccache as lc
P, T0, DUR = 8.14344, 1551.876, 3.871/24
def per_dip(t, f):
    out = []
    n0 = int(np.floor((t.min()-T0)/P)); n1 = int(np.ceil((t.max()-T0)/P))
    for n in range(n0, n1+1):
        tc = T0 + n*P; dt = t - tc
        ins = np.abs(dt) < 0.4*DUR; oo = (np.abs(dt) > 0.75*DUR) & (np.abs(dt) < 2.0*DUR)
        if ins.sum() < 3 or (oo&(dt<0)).sum() < 6 or (oo&(dt>0)).sum() < 6: continue
        c = np.polyfit(dt[oo], f[oo], 1); out.append(1 - np.median(f[ins]) / np.polyval(c, 0.0 + 0*dt[ins]).mean() if False else 1 - np.median(f[ins]/np.polyval(c, dt[ins])))
    return np.array(out)
def summ(name, t, f):
    d = per_dip(t, f); rng = np.random.default_rng(1)
    bs = [np.median(rng.choice(d, len(d))) for _ in range(2000)]
    return dict(curve=name, n_dips=int(len(d)), median_depth_ppm=float(1e6*np.median(d)), range95_ppm=[float(1e6*np.percentile(bs, 2.5)), float(1e6*np.percentile(bs, 97.5))],
                mean_depth_ppm=float(1e6*d.mean()), per_dip_sd_ppm=float(1e6*d.std()))
res = []
import yaml
from transit import data
from transit.cli import cal_path
lcal = yaml.safe_load(open(cal_path('pixel_lightcurve_v1.yaml'))); lcal['_file'] = 'pixel_lightcurve_v1.yaml'
with data.plan('pixels', lcal):
    L = data.load(106734003)
g0 = data.good(L); res.append(summ('DIPLO light curve from TESS images (normalised flux, quality-good)', np.asarray(L['t'])[g0], np.asarray(L['f'])[g0]))
try:
    q = lc.lightcurve(106734003, 'qlp'); g = q.good() if hasattr(q, 'good') else q
    t = np.asarray(g['time'], float); f = np.asarray(g.get('sap_flux', g.get('flux')), float); mm = np.isfinite(t) & np.isfinite(f)
    secs = np.asarray(g['sector'])[mm]; t, f = t[mm], f[mm]
    for s in np.unique(secs): f[secs == s] /= np.nanmedian(f[secs == s])
    res.append(summ('MIT QLP (SAP, per-sector normalised)', t, f))
except Exception as e:
    res.append(dict(curve='MIT QLP', error=f'{type(e).__name__}: {e}'[:200]))
json.dump(res, open('data/depth_compare.json', 'w'), indent=1); print(json.dumps(res, indent=1))
