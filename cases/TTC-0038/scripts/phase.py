"""TOI-2265.01 (TIC 310231275): direct measurements at NASA's period, independent of the toolkit's search.
1) the dip on the toolkit's detrended light curve (periodic.prep) at a fixed period: epoch, depth, odd/even,
   halfway dip, per sector; a period scan near NASA's period; and where 0.8294 d ranks in a 0.5-3 d box search.
2) the brightness wave: the light curve WITHOUT detrending (PDCSAP, each sector divided by its median), folded
   on the period, fitted with sine waves at the orbit (1x) and twice per orbit (2x, the egg-shape signal of a
   star pair), dips masked. Lomb-Scargle of the same.
Usage: python phase.py OUTDIR [SOURCE: tess-spoc (default, the toolkit's) | spoc2min]"""
import json, sys, os
import numpy as np
from astropy.timeseries import BoxLeastSquares, LombScargle
from transit import data, periodic

TIC = 310231275
P0, T00, PERR = 0.829408439616925, 2458956.331721 - 2457000.0, 3.737588e-05
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
SRC = sys.argv[2] if len(sys.argv) > 2 else 'tess-spoc'
L = data.load(TIC, source=SRC); st = data.star(TIC)
t, f, sd, _ = periodic.prep(L, star=st)
R = dict(tic=TIC, source=SRC, sectors=sorted(set(int(x) for x in L['s'])), n_points=int(len(t)), sd_ppm=float(sd * 1e6))

# --- 1. period scan near NASA's period (+-5 sigma), duration 0.3-2.5 h
bls = BoxLeastSquares(t, f, dy=np.full(len(t), sd))
durs = np.array([0.3, 0.45, 0.6, 0.8, 1.0, 1.3, 1.7, 2.2]) / 24
Pg = np.linspace(P0 - 5 * PERR, P0 + 5 * PERR, 401)
r = bls.power(Pg, durs, objective='snr', oversample=30)
j = int(np.argmax(r.depth_snr))
P, t0, D = float(r.period[j]), float(r.transit_time[j]), float(r.duration[j])
R['near_toi'] = dict(P=P, t0=t0, dur_h=D * 24, depth_ppm=float(r.depth[j] * 1e6), depth_e_ppm=float(r.depth_err[j] * 1e6), snr=float(r.depth_snr[j]))
# epoch shift vs NASA's prediction
n = np.round((t0 - T00) / P0)
R['near_toi']['epoch_offset_vs_toi_min'] = float(((t0 - T00) - n * P0) * 1440)
R['near_toi']['toi_prediction_sigma_min'] = float(np.hypot(0.0012037436, n * PERR) * 1440)

# --- wide scan 0.5-3 d: rank of NASA's period (SDE)
Pw = np.exp(np.linspace(np.log(0.5), np.log(3.0), 60000))
rw = bls.power(Pw, durs, objective='snr', oversample=5)
pw = rw.depth_snr
sde = (pw - np.median(pw)) / np.std(pw)
near = np.abs(Pw / P0 - 1) < 0.002
order = np.argsort(-sde)
peaks = []
for k in order:
    if all(abs(Pw[k] / q['P'] - 1) > 0.01 for q in peaks):
        peaks.append(dict(P=float(Pw[k]), sde=float(sde[k]), snr=float(pw[k])))
    if len(peaks) >= 10: break
R['wide_scan'] = dict(range_d=[0.5, 3.0], sde_at_toi=float(sde[near].max()), snr_at_toi=float(pw[near].max()),
                      rank_of_toi=1 + sum(1 for q in peaks if q['sde'] > sde[near].max() and abs(q['P'] / P0 - 1) > 0.002),
                      top_peaks=peaks)

# --- odd/even, halfway dip, per sector, at the fixed ephemeris
ph = ((t - t0) / P + 0.5) % 1 - 0.5
ep = np.round((t - t0) / P).astype(int)
intr = np.abs(ph * P) < D / 2
def dep(m):
    k = int(m.sum()); return (float((1 - f[m].mean()) * 1e6), float(sd / np.sqrt(k) * 1e6), k) if k else (None, None, 0)
R['depth'] = dep(intr)
R['odd'] = dep(intr & (ep % 2 == 1)); R['even'] = dep(intr & (ep % 2 == 0))
o, e = R['odd'], R['even']
R['odd_even_sigma'] = float(abs(o[0] - e[0]) / np.hypot(o[1], e[1]))
ph2 = ((t - t0) / P) % 1
R['secondary_0p5'] = dep(np.abs(ph2 - 0.5) < D / 2 / P)
s_arr = L['s'][np.clip(np.searchsorted(L['t'], t), 0, len(L['t']) - 1)]
R['per_sector'] = {int(s): dep(intr & (s_arr == s)) for s in sorted(set(int(x) for x in s_arr))}
# fold at twice the period: are the two halves the same depth? (same as odd/even, by construction)
# --- binned fold for the figure
bins = np.linspace(-0.5, 0.5, 101)
idx = np.digitize(ph, bins) - 1
R['fold_binned'] = dict(phase=((bins[:-1] + bins[1:]) / 2).tolist(),
                        flux_ppm=[float((f[idx == i].mean() - 1) * 1e6) if (idx == i).sum() else None for i in range(100)])

# --- 2. brightness wave on the light curve without detrending
tr, fr, sr = np.asarray(L['t']), np.asarray(L['f'], float), np.asarray(L['s'])
ok = np.isfinite(tr) & np.isfinite(fr)
tr, fr, sr = tr[ok], fr[ok], sr[ok]
for s in np.unique(sr):
    m = sr == s; fr[m] = fr[m] / np.median(fr[m])
# remove slow drifts longer than 3 days per sector (a straight line + quadratic per orbit-of-TESS half), keep < 1 d waves
fr_d = fr.copy()
for s in np.unique(sr):
    m = sr == s; ts = tr[m]
    gaps = np.where(np.diff(ts) > 0.5)[0]
    seg = np.split(np.arange(m.sum()), gaps + 1)
    for g in seg:
        if len(g) < 50: continue
        x = ts[g] - ts[g].mean(); c = np.polyfit(x, fr[m][g], 2)
        tmp = fr_d[m]; tmp[g] = fr[m][g] / np.polyval(c, x); fr_d[m] = tmp
php = ((tr - t0) / P) % 1
dip = (np.abs(((tr - t0) / P + 0.5) % 1 - 0.5) * P < D)       # mask twice the dip length
clip = np.abs(fr_d - np.median(fr_d)) < 5 * np.std(fr_d)
use = (~dip) & clip
def harmfit(tt, ff, PP, tz):
    x = 2 * np.pi * ((tt - tz) / PP)
    A = np.vstack([np.ones_like(x), np.cos(x), np.sin(x), np.cos(2 * x), np.sin(2 * x)]).T
    c, res, *_ = np.linalg.lstsq(A, ff, rcond=None)
    rr = ff - A @ c
    cov = np.linalg.inv(A.T @ A) * np.var(rr)
    # red-noise inflation: scatter of 30-min bins vs white
    return c, np.sqrt(np.diag(cov)), rr
c, ce, rr = harmfit(tr[use], fr_d[use], P, t0)
# inflate errors by the binned-noise factor
k = np.floor((tr[use] - tr[use][0]) / (0.5 / 24)).astype(int)
_, inv, cnt = np.unique(k, return_inverse=True, return_counts=True)
mb = np.bincount(inv, rr) / cnt
good = cnt > 0.5 * np.median(cnt)
beta = float(np.std(mb[good]) / (np.std(rr) / np.sqrt(np.median(cnt))))
ce = ce * max(beta, 1)
names = ['offset', 'cos_1x', 'sin_1x', 'cos_2x', 'sin_2x']
R['wave'] = dict(note='flux = 1 + a cos(2pi phase) + b sin(2pi phase) + c cos(4pi phase) + d sin(4pi phase); phase 0 = mid-dip; ppm; '
                      'errors inflated by the 30-min red-noise factor beta',
                 beta=beta, n=int(use.sum()),
                 **{nm: [float(c[i] * 1e6), float(ce[i] * 1e6)] for i, nm in enumerate(names)})
amp1 = float(np.hypot(c[1], c[2]) * 1e6); amp2 = float(np.hypot(c[3], c[4]) * 1e6)
R['wave']['amp_1x_ppm'] = amp1; R['wave']['amp_2x_ppm'] = amp2
R['wave']['phase_of_max_1x'] = float((np.arctan2(c[2], c[1]) / (2 * np.pi)) % 1)
# per sector 1x wave
R['wave_per_sector'] = {}
for s in np.unique(sr):
    m = use & (sr == s)
    cs, cse, _ = harmfit(tr[m], fr_d[m], P, t0)
    R['wave_per_sector'][int(s)] = dict(cos_1x=float(cs[1] * 1e6), sin_1x=float(cs[2] * 1e6), cos_2x=float(cs[3] * 1e6), sin_2x=float(cs[4] * 1e6),
                                         amp_1x=float(np.hypot(cs[1], cs[2]) * 1e6), err=float(cse[1] * 1e6 * max(beta, 1)))
# Lomb-Scargle 0.1-15 d, without detrending (each sector normalised only)
fq = np.linspace(1 / 15, 10, 200000)
for lab, ff in (('raw', fr), ('drift_removed', fr_d)):
    m = (~dip) & np.isfinite(ff)
    pw = LombScargle(tr[m], ff[m]).power(fq)
    top = []
    for kk in np.argsort(-pw):
        Pk = 1 / fq[kk]
        if all(abs(Pk / q['P'] - 1) > 0.02 for q in top):
            top.append(dict(P=float(Pk), power=float(pw[kk])))
        if len(top) >= 6: break
    R[f'lomb_scargle_{lab}'] = top
# binned wave fold for the figure
bw = np.linspace(0, 1, 41); iw = np.digitize(php[use], bw) - 1
R['wave_binned'] = dict(phase=((bw[:-1] + bw[1:]) / 2).tolist(),
                        flux_ppm=[float((fr_d[use][iw == i].mean() - 1) * 1e6) for i in range(40)],
                        err_ppm=[float(fr_d[use][iw == i].std() / np.sqrt((iw == i).sum()) * 1e6 * max(beta, 1)) for i in range(40)])
# per sector Lomb-Scargle peak (dips masked) and the wave fitted at twice NASA's period
R['ls_per_sector'] = {}
for s_ in np.unique(sr):
    m = (~dip) & (sr == s_)
    fq2 = np.linspace(1 / 10, 4, 40000); pw2 = LombScargle(tr[m], fr_d[m]).power(fq2)
    kk = int(np.argmax(pw2)); amp = None
    c2, _, _ = harmfit(tr[m], fr_d[m], 1 / fq2[kk], t0)
    R['ls_per_sector'][int(s_)] = dict(P=float(1 / fq2[kk]), power=float(pw2[kk]), amp_ppm=float(np.hypot(c2[1], c2[2]) * 1e6),
                                       amp_half_ppm=float(np.hypot(c2[3], c2[4]) * 1e6))
c2, ce2, _ = harmfit(tr[use], fr_d[use], 2 * P, t0)
R['wave_at_2P'] = dict(P=2 * P, note='same model with the period doubled: 1x = once per 1.659 d, 2x = twice (= once per NASA period)',
                       **{nm: [float(c2[i] * 1e6), float(ce2[i] * 1e6 * max(beta, 1))] for i, nm in enumerate(names)})
json.dump(R, open(os.path.join(out, 'phase.json'), 'w'), indent=1)

import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
x = np.array(R['fold_binned']['phase']) * P * 24; y = np.array(R['fold_binned']['flux_ppm'], float)
ax[0].plot(ph * P * 24, (f - 1) * 1e6, ',', color='0.75'); ax[0].plot(x, y, 'o-', color='C0', ms=3)
ax[0].set_xlim(-6, 6); ax[0].set_ylim(-1500, 1000); ax[0].axvspan(-D * 12, D * 12, color='C1', alpha=0.15)
ax[0].set_xlabel('hours from mid-dip'); ax[0].set_ylabel('brightness change (ppm)')
ax[0].set_title(f'Folded on {P:.5f} d: {R["depth"][0]:.0f} ± {R["depth"][1]:.0f} ppm')
xb = np.array(R['wave_binned']['phase']); yb = np.array(R['wave_binned']['flux_ppm']); eb = np.array(R['wave_binned']['err_ppm'])
ax[1].errorbar(np.r_[xb, xb + 1], np.r_[yb, yb], np.r_[eb, eb], fmt='o', ms=3, color='C0')
xx = np.linspace(0, 2, 400); X = 2 * np.pi * xx
ax[1].plot(xx, (c[0] - 1 + c[1] * np.cos(X) + c[2] * np.sin(X) + c[3] * np.cos(2 * X) + c[4] * np.sin(2 * X)) * 1e6, color='C3')
ax[1].set_xlabel('orbit phase (0 and 1 = dip)'); ax[1].set_ylabel('brightness change (ppm)')
ax[1].set_title(f'Brightness wave, dips masked: 1x {amp1:.0f} ppm, 2x {amp2:.0f} ppm')
fig.tight_layout(); fig.savefig(os.path.join(out, 'fold_and_wave.png'), dpi=110)
print(json.dumps({k: R[k] for k in ('near_toi', 'depth', 'odd', 'even', 'odd_even_sigma', 'secondary_0p5', 'per_sector', 'wave', 'wave_per_sector', 'lomb_scargle_raw', 'lomb_scargle_drift_removed', 'ls_per_sector', 'wave_at_2P')}, indent=1))
print(json.dumps({k: v for k, v in R['wide_scan'].items()}, indent=1))
