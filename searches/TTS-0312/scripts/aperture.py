"""TTS-0312 (Q-0124): own full-frame photometry (TESScut) of the 4 depth-trend leads: early vs late sectors, 1x1, 3x3, 5x5 pixel apertures,
next to the SPOC value in the same sectors. Fixed ephemeris and shape from the SPOC global fit; only depth is fitted. Measures only."""
import sys, json, warnings
sys.path.insert(0, 'tools'); sys.path.insert(0, 'searches/TTS-0274/scripts')
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
import hunt_kit as hk, trend as tr, lccache as lc
from transit import data
warnings.filterwarnings('ignore')
smp = pd.read_csv('searches/TTS-0274/data/sample.csv').set_index('TIC ID')
PLAN = {230088370: ([56, 58], [84, 85]), 277447970: ([56, 57], [83, 84]), 196201652: ([56], [82, 83]), 387259626: ([56, 58], [85, 86])}

def detrend_t(t, f, t0, P, T):
    """per-sector running median in TIME (works for 2-min and 200-s cadence), transits masked."""
    ph = (t - t0 + .5 * P) % P - .5 * P; ff = f.copy(); ff[np.abs(ph) < .8 * T] = np.nan
    good = np.isfinite(ff)
    if good.sum() < 200: return None
    dt = np.median(np.diff(t)); w = int(max(.75, 3 * T) / dt) | 1
    base = np.interp(t, t[good], median_filter(ff[good], size=min(w, good.sum() // 2 * 2 - 1), mode='nearest'))
    return f / base

def fit_depth(t, f, sec, t0, P, T, ratio, d0):
    ts, fs = [], []
    for s in np.unique(sec):
        i = sec == s
        fd = detrend_t(t[i], f[i], t0, P, T)
        if fd is None: continue
        ts.append(t[i]); fs.append(fd)
    if not ts: return None
    t, fd = np.concatenate(ts), np.concatenate(fs)
    ph = (t - t0 + .5 * P) % P - .5 * P; k = np.abs(ph) < 2.5 * T; t, fd = t[k], fd[k]
    oot = np.abs(ph[k]) > 1.0 * T
    sig = 1.4826 * np.median(np.abs(fd[oot] - np.median(fd[oot])))
    g = lambda p: (fd - tr.trap(t, t0, P, p[0], T, ratio * T)) / sig
    r = least_squares(g, [d0], x_scale=[.1 * d0], bounds=([0], [3 * d0]))
    J = r.jac; e = float(np.sqrt(1 / (J.T @ J)[0, 0]) * max(1, np.sqrt(np.sum(r.fun ** 2) / max(1, len(t) - 1))))
    return float(r.x[0]), e

out = {}
for tic, (early, late) in PLAN.items():
    r = smp.loc[tic]; P = r['Period (days)']; t0 = r['Epoch (BJD)'] - 2457000; T = r['Duration (hours)'] / 24; d = r['Depth (ppm)'] * 1e-6
    L = data.load(tic); t, f, s = tr.prep(L)
    # global ephemeris/shape from SPOC (same code as TTS-0274)
    fd = tr.detrend(t, f, s, t0, P, T); ok = np.isfinite(fd); tt, ff = t[ok], fd[ok]
    ph = (tt - t0 + .5 * P) % P - .5 * P; nr = np.abs(ph) < 2.5 * T; tt, ff = tt[nr], ff[nr]
    sig = 1.4826 * np.median(np.abs(ff - np.median(ff)))
    g = lambda p: (ff - tr.trap(tt, p[0], P + p[1], p[2], p[3], p[4])) / sig
    q = least_squares(g, [t0, 0, d, T, .15 * T], x_scale=[.003, 1e-5, .1 * d, .1 * T, .05 * T], bounds=([t0 - .2, -2e-3, 0, .3 * T, 1e-3], [t0 + .2, 2e-3, 3 * d, 2.5 * T, .5 * T]))
    t0g, dP, dg, Tg, taug = q.x; Pg = P + dP; ratio = taug / Tg
    res = dict(toi=r['TOI'], early=early, late=late)
    cuts = lc.tesscut(tic, sectors=early + late, size=15, workers=2)
    res['tesscut_sectors'] = sorted(int(k) for k in cuts)
    for label, secs in (('early', early), ('late', late)):
        # SPOC in the same sectors
        m = np.isin(s, secs); res[f'spoc_{label}'] = fit_depth(t[m], f[m], s[m], t0g, Pg, Tg, ratio, dg)
        for half, nm in ((0, '1px'), (1, '3x3'), (2, '5x5')):
            ts, fs, ss = [], [], []
            for sec in secs:
                if sec not in cuts: continue
                p = hk.photometry_file(cuts[sec], half=half); k = (p['quality'] == 0) & np.isfinite(p['flux']) & np.isfinite(p['time'])
                med = np.nanmedian(p['flux'][k]); ts.append(p['time'][k]); fs.append(p['flux'][k] / med); ss.append(np.full(k.sum(), sec))
                res.setdefault('target_from', {})[str(sec)] = [p['target_from'], p['brightest_offset']]
            res[f'{nm}_{label}'] = fit_depth(np.concatenate(ts), np.concatenate(fs), np.concatenate(ss), t0g, Pg, Tg, ratio, dg) if ts else None
    out[str(tic)] = res
    print(tic, res['toi'], {k: (None if v is None else [round(v[0] * 1e6), round(v[1] * 1e6)]) for k, v in res.items() if isinstance(v, (tuple, list)) and k.split('_')[0] in ('spoc', '1px', '3x3', '5x5')}, res.get('target_from'), flush=True)
json.dump(out, open('searches/TTS-0312/data/aperture.json', 'w'), indent=1, default=float)
