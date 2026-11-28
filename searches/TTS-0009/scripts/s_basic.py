# Cheap light-curve tests on the detrended curves: box depth (all, odd, even), secondary eclipse at phase 0.5
# and a scan over all phases (an eccentric binary can put it anywhere), held-out sectors newer than the TOI's
# search, per-sector depth consistency, and depth vs cadence. Errors from the scatter of single-transit depths
# (includes red noise) where >= 8 transits, else white noise.
import sys, numpy as np
from common import *
tic = int(sys.argv[1]); tg = target(tic); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
H = held_out_sector(tg); out = dict(held_out_from_sector=H)
def box(t, f, center=0.0, half=None):
    half = half or 0.35 * D
    x = phase(t - center * P, P, T0)
    inn = np.abs(x) < half; oo = (np.abs(x) > 1.5 * D) & (np.abs(x) < 1.5 * D + 0.5)
    if inn.sum() < 5 or oo.sum() < 20: return None
    n = np.round((t[inn] - center * P - T0) / P).astype(int); base = np.median(f[oo])
    per = np.array([base - f[inn][n == k].mean() for k in np.unique(n)])
    sd = np.std(f[oo]); werr = sd / np.sqrt(inn.sum())
    rerr = np.std(per, ddof=1) / np.sqrt(len(per)) if len(per) >= 8 else np.nan
    return dict(depth_ppm=float((base - f[inn].mean()) * 1e6), err_ppm=float(np.nanmax([werr, rerr]) * 1e6),
                white_err_ppm=float(werr * 1e6), n_transits=int(len(per)), n_pts=int(inn.sum()),
                median_single=float(np.median(per) * 1e6), mean_single=float(np.mean(per) * 1e6))
for src in ['qlp', 'tess-spoc']:
    z = detrended(tic, src)
    if z is None: continue
    t, f, s, c = z['t'], z['f'], z['sector'], z['cad']; n = np.round((t - T0) / P).astype(int); o = {}
    o['all'] = box(t, f); o['odd'] = box(t[n % 2 == 1], f[n % 2 == 1]); o['even'] = box(t[n % 2 == 0], f[n % 2 == 0])
    if o['odd'] and o['even']:
        o['odd_even_sigma'] = abs(o['odd']['depth_ppm'] - o['even']['depth_ppm']) / np.hypot(o['odd']['err_ppm'], o['even']['err_ppm'])
    o['secondary_0.5'] = box(t, f, 0.5)
    sc = []
    for ph in np.arange(0.1, 0.901, 0.01):
        b = box(t, f, ph)
        if b: sc.append((ph, b['depth_ppm'], b['err_ppm']))
    sc = np.array(sc); snr = sc[:, 1] / sc[:, 2]; i = int(np.argmax(snr))
    o['secondary_scan'] = dict(best_phase=float(sc[i, 0]), depth_ppm=float(sc[i, 1]), sigma=float(snr[i]), n_trials=len(sc),
                               p99_abs_sigma=float(np.percentile(np.abs(snr), 99)), min_sigma=float(snr.min()))
    if H:
        o['before_holdout'] = box(t[s < H], f[s < H]); o['held_out'] = box(t[s >= H], f[s >= H])
        if o['held_out'] and o['before_holdout']:
            a, b = o['held_out'], o['before_holdout']; o['held_out_diff_sigma'] = (a['depth_ppm'] - b['depth_ppm']) / np.hypot(a['err_ppm'], b['err_ppm'])
    per_sec = {}
    for sec in np.unique(s):
        b = box(t[s == sec], f[s == sec])
        if b: per_sec[int(sec)] = (round(b['depth_ppm'], 1), round(b['white_err_ppm'], 1))
    d = np.array([v[0] for v in per_sec.values()]); e = np.array([v[1] for v in per_sec.values()])
    w = 1 / e ** 2; mu = np.sum(w * d) / w.sum(); o['per_sector'] = per_sec
    o['per_sector_chi2r'] = float(np.sum(w * (d - mu) ** 2) / max(len(d) - 1, 1)); o['n_sectors_with_dip'] = len(d)
    per_cad = {}
    for cc in np.unique(np.round(c * 1440)):
        m = np.round(c * 1440) == cc; b = box(t[m], f[m])
        if b: per_cad[f'{int(cc)}min'] = (round(b['depth_ppm'], 1), round(b['err_ppm'], 1))
    o['per_cadence'] = per_cad
    out[src] = o
    print(src, {k: (v if not isinstance(v, dict) else {a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items()}) for k, v in o.items() if k not in ('per_sector',)})
save(tic, 'basic.json', out)
