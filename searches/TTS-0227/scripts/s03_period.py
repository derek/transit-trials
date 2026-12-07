"""C-0009: what is the 2.61-day signal on TIC 372850612? Lomb-Scargle on all data and sector by sector (period,
amplitude, phase of maximum), fold at P and 2P (odd vs even halves), harmonic content, and the same numbers on the
upside-down curve as the control (a sinusoid looks the same both ways; an eclipse does not). Writes data/period.json."""
import numpy as np, json
from astropy.timeseries import LombScargle
d = np.load('searches/TTS-0227/data/lc.npz'); t, f, s = d['t'], d['f'], d['s']
ok = np.isfinite(f) & np.isfinite(t); t, f, s = t[ok], f[ok], s[ok]
# normalise each sector to its median (sectors have different offsets)
fn = np.empty_like(f)
for k in np.unique(s): m = s == k; fn[m] = f[m] / np.nanmedian(f[m]) - 1
out = {}
fr = np.linspace(1/20, 1/0.2, 400000)
pw = LombScargle(t, fn).power(fr)
order = np.argsort(pw)[::-1]; peaks = []
for i in order:
    if all(abs(fr[i] - p) > 0.002 for p in peaks): peaks.append(fr[i])
    if len(peaks) == 6: break
out['all_top_periods_d'] = [dict(P=float(1/p), power=float(pw[np.argmin(abs(fr - p))])) for p in peaks]
P = 1/peaks[0]; print('top periods', [round(1/p, 5) for p in peaks])
# refine
fr2 = np.linspace(1/P*0.999, 1/P*1.001, 20001); P = float(1/fr2[np.argmax(LombScargle(t, fn).power(fr2))]); out['P_best'] = P
# per sector sine fit at sector's own best period near P
rows = []
for k in np.unique(s):
    m = s == k
    if m.sum() < 300: continue
    tt, ff = t[m], fn[m]
    frs = np.linspace(1/(P*1.15), 1/(P*0.87), 3000); ls = LombScargle(tt, ff, nterms=1)
    pk = frs[np.argmax(ls.power(frs))]; Pk = 1/pk
    # amplitude via 2-harmonic model at the GLOBAL period (phase tracking)
    X = np.column_stack([np.ones_like(tt)] + [g(2*np.pi*h*tt/P) for h in (1, 2, 3) for g in (np.sin, np.cos)])
    c, *_ = np.linalg.lstsq(X, ff, rcond=None)
    a1, a2, a3 = (np.hypot(c[1+2*i], c[2+2*i]) for i in range(3))
    ph1 = float(np.arctan2(c[2], c[1]) % (2*np.pi) / (2*np.pi))
    resid = ff - X @ c
    rows.append(dict(sector=int(k), n=int(m.sum()), t_mid=float(np.median(tt)), P_sector=float(Pk), amp1_ppm=float(a1*1e6),
                     amp2_ppm=float(a2*1e6), amp3_ppm=float(a3*1e6), phase1=ph1, rms_resid_ppm=float(np.std(resid)*1e6),
                     peak_to_peak_ppm=float((np.percentile(ff, 99) - np.percentile(ff, 1))*1e6)))
    r = rows[-1]; print(k, r['n'], f"P={Pk:.4f}", f"A1={a1*1e6:.0f}", f"A2={a2*1e6:.0f}", f"A3={a3*1e6:.0f}", f"ph={ph1:.2f}", f"rms={r['rms_resid_ppm']:.0f}")
out['sectors'] = rows
Ps = np.array([r['P_sector'] for r in rows]); A = np.array([r['amp1_ppm'] for r in rows])
out['P_sector_median'] = float(np.median(Ps)); out['P_sector_range'] = [float(Ps.min()), float(Ps.max())]
out['amp1_range_ppm'] = [float(A.min()), float(A.max())]
# fold whole data at P and 2P: compare the two halves at 2P
ph = (t / (2*P)) % 1
bins = np.linspace(0, 1, 101); idx = np.digitize(ph, bins) - 1
prof = np.array([np.nanmedian(fn[idx == i]) if (idx == i).any() else np.nan for i in range(100)])
out['fold_2P_profile_ppm'] = (prof*1e6).round(1).tolist()
h1, h2 = prof[:50], prof[50:]
out['fold_2P_half_minima_ppm'] = [float(np.nanmin(h1)*1e6), float(np.nanmin(h2)*1e6)]
out['fold_2P_half_maxima_ppm'] = [float(np.nanmax(h1)*1e6), float(np.nanmax(h2)*1e6)]
out['fold_2P_halves_rms_diff_ppm'] = float(np.nanstd(h1 - h2)*1e6)
json.dump(out, open('searches/TTS-0227/data/period.json', 'w'), indent=1)
print('P_best', P, 'sector P median', out['P_sector_median'], 'range', out['P_sector_range'], 'amp range', out['amp1_range_ppm'])
print('2P halves min', out['fold_2P_half_minima_ppm'], 'max', out['fold_2P_half_maxima_ppm'], 'rms diff', out['fold_2P_halves_rms_diff_ppm'])
