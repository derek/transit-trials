"""One-star colour check of Goliath (TTC-0023, TIC 93622019) in Gaia DR4 G, BP, RP. Information only, not a vetting test.
Ephemeris: cases/TTC-0023/predictions/timing.json (QLP, P 2.123887657 +- 1.6e-6 d, t0 BTJD 1573.7037); extrapolating to
Gaia's epochs (BTJD -106..1857) shifts the mid-time by under 3 minutes, so no smearing. Gaia time is BJD-2455197.5 -> BTJD = t - 1802.5.
Method fixed before looking at the result: box depth = 1 - mean(in)/mean(out), in = |phase| < T14/2 (T14 = 2.9 h);
flux clipped at 5 robust sigma first (same as rule.py) but ONLY outside the predicted transit (first run clipped the deep in-transit points themselves: G kept 0 in-transit points, BP 5, RP 1); error and a null from 5,000 random phase shifts that keep the
in-transit window clear of the true transit."""
import json, numpy as np, pandas as pd, sys
sys.path.insert(0, '/home/user/transit-trials/searches/TTS-0171/scripts'); import rule
D = '/home/user/transit-trials/searches/TTS-0171/data/'
P, t0, T14 = 2.123887657141224, 1573.7036962571835, 2.9 / 24
d = pd.read_csv(D + 'gaia/93622019.csv'); rng = np.random.default_rng(2027); out = {}
def depth(t, f, shift=0.0):
    ph = ((t - 1802.5 - t0 - shift + P / 2) % P) - P / 2
    i = np.abs(ph) < T14 / 2
    if i.sum() < 1 or (~i).sum() < 5: return np.nan, int(i.sum())
    return 1 - f[i].mean() / f[~i].mean(), int(i.sum())
for b in ['G', 'BP', 'RP']:
    g = d[d.band == b]; t = g.time.values; f = g.flux.values / np.median(g.flux.values)
    s = 1.4826 * np.median(np.abs(f - np.median(f))); ph0 = ((t - 1802.5 - t0 + P / 2) % P) - P / 2; k = (np.abs(f - np.median(f)) < rule.CLIP_SIGMA * s) | (np.abs(ph0) < T14 / 2); t, f = t[k], f[k]
    dep, nin = depth(t, f)
    null = np.array([depth(t, f, sh)[0] for sh in rng.uniform(1.5 * T14, P - 1.5 * T14, 5000)]); null = null[np.isfinite(null)]
    out[b] = dict(n=int(len(f)), n_in=nin, depth_ppm=dep * 1e6, null_sd_ppm=float(null.std() * 1e6), snr=float(dep / null.std()), p_null_ge=float((null >= dep).mean()))
r = out['BP']['depth_ppm'] / out['RP']['depth_ppm']
e = r * np.hypot(out['BP']['null_sd_ppm'] / out['BP']['depth_ppm'], out['RP']['null_sd_ppm'] / out['RP']['depth_ppm'])
out['BP_over_RP'] = dict(ratio=float(r), err=float(e)); out['TESS_QLP_depth_ppm'] = 10760
json.dump(out, open(D + 'goliath_colour.json', 'w'), indent=1); print(json.dumps(out, indent=1))
