"""Gaia B10: TESS QLP t0 for TIC 155486257 (1.190643 d orbit, TTS-0048), then fold the Gaia DR4 G snapshots of
each nearby DR4 source on that ephemeris. Usage: tess155.py OUT_JSON EPOCH_CSV..."""
import sys, json, numpy as np, pandas as pd, lccache
P = 1.190643
d = lccache.lightcurve(155486257, 'qlp')
t = np.asarray(d['time'], float); sec = np.asarray(d['sector'])
f = np.full(len(t), np.nan)
for k in ('kspsap_flux', 'det_flux'):
    if k in d: f = np.where(np.isfinite(f), f, np.asarray(d[k], float))
q = np.asarray(d['quality']); m = np.isfinite(t) & np.isfinite(f) & (q == 0)
t, f, sec = t[m], f[m], sec[m]
for s in np.unique(sec):
    k = sec == s; f[k] = f[k]/np.nanmedian(f[k])
nb = 300; ph = ((t - t.min())/P) % 1; i = (ph*nb).astype(int)
b = np.bincount(i, f, nb)/np.maximum(np.bincount(i, minlength=nb), 1)
j = int(np.argmin(b)); t0 = t.min() + (j + 0.5)/nb*P
# refine t0 within +-0.02 d by box minimisation, half-width from the fold
ph2 = ((t - t0)/P + 0.5) % 1 - 0.5
inb = np.abs(ph2) < 0.004
w = np.where(b < 1 - 0.5*(1 - b.min()))[0]
out = dict(tess_sectors=sorted(map(int, np.unique(sec))), tess_n=int(len(t)), P=P, t0_btjd=float(t0),
           tess_primary_depth_pct=float(100*(1 - b.min())), fold_bins_below_half_depth=int(len(w)),
           tess_t_range=[float(t.min()), float(t.max())])
# secondary
bb = b.copy(); bb[[(j+k) % nb for k in range(-30, 31)]] = 1; j2 = int(np.argmin(bb))
out['tess_secondary_phase'] = float(((j2 - j) % nb)/nb); out['tess_secondary_depth_pct'] = float(100*(1 - b[j2]))
half_w = 0.5*len([k for k in range(-30, 31) if b[(j+k) % nb] < 1 - 0.5*(1 - b.min())])/nb*P
out['tess_primary_fwhm_h'] = 2*half_w*24
res = {}
for p in sys.argv[2:]:
    E = pd.read_csv(p); E = E[np.isfinite(E.g_flux) & (E.g_flux > 0)]
    tb = E.g_obs_time.values + 2455197.5 - 18.6/86400 - 2457000
    y = E.g_flux.values/np.median(E.g_flux.values); sc = 1.4826*np.median(np.abs(y - 1))
    ph = ((tb - t0)/P + 0.5) % 1 - 0.5
    hw = max(half_w/P, 0.01)
    prim = np.abs(ph) < hw; seco = np.abs(np.abs(ph) - 0.5) < hw
    outside = ~prim & ~seco
    r = dict(n=int(len(y)), scatter_pct=100*sc)
    for name, mk in [('primary', prim), ('secondary', seco)]:
        r[name] = dict(n=int(mk.sum()), mean_drop_pct=float(100*(1 - y[mk].mean())) if mk.any() else None,
                       err_pct=float(100*sc/np.sqrt(max(mk.sum(), 1))))
    r['outside_mean_drop_pct'] = float(100*(1 - y[outside].mean()))
    r['lows_4sig_phases'] = sorted(float(x) for x in ph[y < 1 - 4*sc])
    res[str(E.source_id.iloc[0])] = r
out['gaia'] = res
json.dump(out, open(sys.argv[1], 'w'), indent=1); print(json.dumps(out, indent=1))
