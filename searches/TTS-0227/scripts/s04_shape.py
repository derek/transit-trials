"""C-0009: shape of the 1.3065/2.613-day signal on TIC 372850612. Fine fold at P1=1.3065 d (dip width, depth,
anything at phase 0.5), odd vs even dips at 2*P1, depth per sector, and centroid shift in the dip vs out of it
(c1, c2 = flux-weighted column/row) as a first is-it-on-this-star check. Writes data/shape.json."""
import numpy as np, json
d = np.load('searches/TTS-0227/data/lc.npz'); t, f, s, c1, c2 = d['t'], d['f'], d['s'], d['c1'], d['c2']
ok = np.isfinite(f) & np.isfinite(t); t, f, s, c1, c2 = t[ok], f[ok], s[ok], c1[ok], c2[ok]
fn = np.empty_like(f); x = np.empty_like(f); y = np.empty_like(f)
for k in np.unique(s):
    m = s == k; fn[m] = f[m]/np.nanmedian(f[m]) - 1; x[m] = c1[m]-np.nanmedian(c1[m]); y[m] = c2[m]-np.nanmedian(c2[m])
P = json.load(open('searches/TTS-0227/data/period.json'))['P_best']
# epoch: phase of minimum in coarse fold
ph = (t/P) % 1; b = np.linspace(0, 1, 401); i = np.digitize(ph, b)-1
prof = np.array([np.nanmedian(fn[i == j]) for j in range(400)]); jmin = int(np.nanargmin(prof)); T0 = (b[jmin]+0.00125)*P
ph = ((t - T0)/P + 0.5) % 1 - 0.5   # dip at 0
b = np.linspace(-0.5, 0.5, 401); i = np.digitize(ph, b)-1
prof = np.array([np.nanmedian(fn[i == j]) for j in range(400)]); mid = (b[:-1]+b[1:])/2
oot = np.nanmedian(prof[np.abs(mid) > 0.15]); depth = oot - np.nanmin(prof)
inside = mid[prof < oot - depth/2]; fwhm_ph = float(inside.max()-inside.min()) if len(inside) else np.nan
near_half = np.abs(np.abs(mid) - 0.5) < 0.02; sec = float(oot - np.nanmedian(prof[near_half]))
# total duration: where profile drops below oot - 3*scatter of oot bins
sc = np.nanstd(prof[np.abs(mid) > 0.15]); below = mid[prof < oot - 3*sc]
dur_ph = float(below.max()-below.min()) if len(below) else np.nan
# odd/even at 2P
n = np.round((t - T0)/P).astype(int); intr = np.abs(ph) < fwhm_ph/2
odd = intr & (n % 2 == 1); even = intr & (n % 2 == 0)
oe = dict(odd_ppm=float(-np.nanmedian(fn[odd])*1e6), even_ppm=float(-np.nanmedian(fn[even])*1e6),
          odd_err=float(np.nanstd(fn[odd])/np.sqrt(odd.sum())*1e6*1.25), even_err=float(np.nanstd(fn[even])/np.sqrt(even.sum())*1e6*1.25))
# depth per sector and centroid shift
per = []
for k in np.unique(s):
    m = s == k; inn = m & intr; out = m & (np.abs(ph) > 0.15)
    if inn.sum() < 5: continue
    per.append(dict(sector=int(k), n_in=int(inn.sum()), depth_ppm=float((np.nanmedian(fn[out])-np.nanmedian(fn[inn]))*1e6),
                    dx_mpix=float((np.nanmedian(x[inn])-np.nanmedian(x[out]))*1e3), dy_mpix=float((np.nanmedian(y[inn])-np.nanmedian(y[out]))*1e3),
                    sx=float(np.nanstd(x[out])*1e3/np.sqrt(inn.sum())), sy=float(np.nanstd(y[out])*1e3/np.sqrt(inn.sum()))))
D = np.array([p['depth_ppm'] for p in per])
res = dict(P=P, T0_btjd=float(T0), depth_ppm=float(depth*1e6), fwhm_hours=fwhm_ph*P*24, duration_hours_3sigma=dur_ph*P*24,
           phase05_depth_ppm=sec*1e6, oot_scatter_bin_ppm=float(sc*1e6), odd_even=oe, per_sector=per,
           depth_sector_median_ppm=float(np.median(D)), depth_sector_range_ppm=[float(D.min()), float(D.max())],
           depth_sector_std_ppm=float(np.std(D)),
           profile=[[round(float(a), 4), round(float(v)*1e6, 0)] for a, v in zip(mid, prof)])
json.dump(res, open('searches/TTS-0227/data/shape.json', 'w'), indent=1)
for k, v in res.items():
    if k not in ('profile', 'per_sector'): print(k, v)
for p in per: print(p)
print('profile near dip', [(a, v) for a, v in res['profile'] if abs(a) < 0.08])
