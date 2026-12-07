"""C-0009: the light between dips of TIC 372850612. Fit the out-of-dip light (|phase| > 0.05 from the dip) with
cos/sin of 1x and 2x the orbit: -cos(1x) = reflected/heated light (brightest opposite the dip), cos(2x) = ellipsoidal
(star stretched by a heavy companion; two minima per orbit), sin(1x) = Doppler beaming. Also the depth at phase 0.5
(a second eclipse) and at phase 0.83 (where NASA's second, weak TCE sits). Control: same fit at a decoy period
(P x 1.0137, a non-commensurate value) where every term should be near zero. Writes data/phasecurve.json."""
import numpy as np, json
d = np.load('searches/TTS-0226/data/lc.npz'); t, f, s = d['t'], d['f'], d['s']
ok = np.isfinite(f) & np.isfinite(t); t, f, s = t[ok], f[ok], s[ok]
fn = np.empty_like(f)
for k in np.unique(s): m = s == k; fn[m] = f[m]/np.nanmedian(f[m]) - 1
sh = json.load(open('searches/TTS-0226/data/shape.json')); P0, T0 = sh['P'], sh['T0_btjd']
def fit(P):
    ph = ((t - T0)/P + 0.5) % 1 - 0.5
    ph_real = ((t - T0)/P0 + 0.5) % 1 - 0.5
    m = np.abs(ph_real) > 0.05          # dips masked at the REAL period for both the real fit and the decoy
    w = 2*np.pi*ph[m]
    X = np.column_stack([np.ones(m.sum()), np.cos(w), np.sin(w), np.cos(2*w), np.sin(2*w)])
    c, *_ = np.linalg.lstsq(X, fn[m], rcond=None)
    r = fn[m] - X @ c; sig = np.std(r)
    cov = np.linalg.inv(X.T @ X) * sig**2; e = np.sqrt(np.diag(cov))
    # 30-day sector-to-sector drifts inflate errors: use per-sector scatter of the coefficient instead
    per = []
    for k in np.unique(s):
        mk = (s[m] == k)
        if mk.sum() < 300: continue
        ck, *_ = np.linalg.lstsq(X[mk], fn[m][mk], rcond=None); per.append(ck)
    per = np.array(per); es = per.std(0)/np.sqrt(len(per))
    names = ['offset', 'cos1', 'sin1', 'cos2', 'sin2']
    return {n: dict(ppm=float(c[i]*1e6), err_white_ppm=float(e[i]*1e6), err_sectors_ppm=float(es[i]*1e6)) for i, n in enumerate(names)}
out = dict(P=P0, real=fit(P0), decoy=fit(P0*1.0137))
ph = ((t - T0)/P0 + 0.5) % 1 - 0.5
base = np.median(fn[(np.abs(ph) > 0.05)])
for name, c, hw in (('phase_0.5', 0.5, 0.02), ('phase_0.83', -0.17, 0.02)):
    mm = np.abs(((ph - c + 0.5) % 1) - 0.5) < hw
    ref = np.abs(((ph - c + 0.5) % 1) - 0.5)
    ring = (ref > 0.03) & (ref < 0.08)
    out[name] = dict(dip_vs_neighbouring_ppm=float((np.median(fn[ring]) - np.median(fn[mm]))*1e6),
                     err_ppm=float(np.std(fn[mm])/np.sqrt(mm.sum())*1e6*1.4), n=int(mm.sum()))
json.dump(out, open('searches/TTS-0226/data/phasecurve.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
