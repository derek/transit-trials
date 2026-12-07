"""C-0008, TIC 244352837: does the 4.2-day eclipse rhythm hold steady across the TESS sectors?
TESS-SPOC light curve through tools/hunt_kit.py (shared cache / lccache). Steps:
 1. clean (quality 0, finite), divide each sector by its out-of-eclipse median;
 2. rough period/epoch from a straight line through the individual dip minima, then a phase-folded template of the main eclipse;
 3. fit the template to every eclipse with enough points (time shift and depth scale, least squares on a grid);
 4. fit a straight-line ephemeris to the eclipse times; report the period, the scatter, a curvature (period change)
    term, per-sector mean offsets and per-sector depths;
 5. control: shuffle the sector labels among the eclipses 2000 times and see how often the between-sector spread of
    offsets is as large as the real one (a sector-to-sector shift that the shuffle reproduces is chance).
Lead rule written before looking (README): the rhythm counts as NOT steady only if the curvature term is beyond
3 sigma, or the sector-shuffle control gives p < 0.01 for the between-sector spread. Otherwise: steady within the errors."""
import sys, json
sys.path.insert(0, '../../tools')
import numpy as np, hunt_kit as hk
rng = np.random.default_rng(20261207)
lc, src = hk.load(244352837)
t, f, e, q, s = (np.asarray(lc[k], float) for k in 'tfeqs')
ok = (q == 0) & np.isfinite(f) & np.isfinite(e) & np.isfinite(t)
t, f, e, s = t[ok], f[ok], e[ok], s[ok].astype(int)
sectors = sorted(set(s))
cad = {int(k): float(np.median(np.diff(t[s == k]))) * 1440 for k in sectors}

P0 = 4.2054
def fold(P, T0): return ((t - T0) / P + 0.5) % 1 - 0.5
# normalise per sector with points far from minima (iterate)
for k in sectors:
    m = s == k; f[m] /= np.nanmedian(f[m])
# rough ephemeris from the individual dip minima (runs of points below 0.975), straight-line fit
low = np.where(f < 0.975)[0]
grp = np.split(low, np.where(np.diff(t[low]) > 0.3)[0] + 1)
tmin = np.array([t[g][np.argmin(f[g])] for g in grp if len(g)])
ncyc = np.round((tmin - tmin[0]) / P0)
P, T0 = np.polyfit(ncyc, tmin, 1)
print('rough minima', len(tmin), 'P', round(P, 6))
ph = fold(P, T0)
ecl = np.abs(ph) < 0.04
mn = np.argmin([np.median(f[ecl & (np.abs(ph - x) < 0.002)]) if (ecl & (np.abs(ph - x) < 0.002)).sum() else 9 for x in np.linspace(-0.03, 0.03, 61)])
T0 = T0 + np.linspace(-0.03, 0.03, 61)[mn] * P
ph = fold(P, T0)
# eclipse width: where folded binned flux is below 1 - 0.1*depth
bins = np.linspace(-0.1, 0.1, 201); cen = 0.5 * (bins[1:] + bins[:-1])
idx = np.digitize(ph, bins) - 1
prof = np.array([np.median(f[idx == i]) if (idx == i).sum() > 3 else np.nan for i in range(len(cen))])
depth = 1 - np.nanmin(prof)
inecl = cen[prof < 1 - 0.05 * depth]
half = max(abs(inecl.min()), abs(inecl.max())) * P   # days, half-width of eclipse
# re-normalise each sector using out-of-eclipse points only (main and phase 0.5)
oot = (np.abs(ph) > 1.5 * half / P) & (np.abs(np.abs(ph) - 0.5) > 1.5 * half / P)
for k in sectors:
    m = s == k; f[m] /= np.median(f[m & oot])
prof = np.array([np.median(f[idx == i]) if (idx == i).sum() > 3 else np.nan for i in range(len(cen))])
good = np.isfinite(prof)
def template(dt):  # dt in days from mid-eclipse
    return np.interp(dt / P, cen[good], prof[good], left=1, right=1)
depth = 1 - np.nanmin(prof)
print(f'source {src}; sectors {sectors}; cadence min {cad}; P_fold {P:.6f}; T0 {T0:.5f}; depth {depth:.4f}; half-width {half*24:.2f} h')
# per-event fits
n0, n1 = int(np.floor((t.min() - T0) / P)), int(np.ceil((t.max() - T0) / P))
win = 2.0 * half
events = []; dbg = []
shifts = np.linspace(-0.03, 0.03, 1201)   # days (+-43 min), step 0.07 min
for n in range(n0, n1 + 1):
    tc = T0 + n * P
    m = np.abs(t - tc) < win + 0.03
    if m.sum() < 6: dbg.append("few"); continue
    inm = np.abs(t - tc) < half
    exp_in = 2 * half / (np.median(np.diff(t[m])))
    if inm.sum() < 0.7 * exp_in: dbg.append("cov"); continue   # partial eclipse coverage
    # both sides of the minimum covered
    need = 1 if np.median(np.diff(t[m])) > 0.012 else 3   # 30-min sector 14: one point each side
    if (t[inm] < tc - 0.3 * half).sum() < need or (t[inm] > tc + 0.3 * half).sum() < need: dbg.append("sides"); continue
    chi = []
    for d in shifts:
        mod = template(t[m] - tc - d)
        A = np.vstack([np.ones(m.sum()), 1 - mod]).T / e[m][:, None]
        c, *_ = np.linalg.lstsq(A, f[m] / e[m], rcond=None)
        chi.append(((f[m] - (c[0] + c[1] * (1 - mod))) ** 2 / e[m] ** 2).sum())
    chi = np.array(chi); i = int(np.argmin(chi))
    if i in (0, len(chi) - 1): dbg.append(("edge", n)); continue
    red = chi[i] / max(m.sum() - 3, 1)
    # 1-sigma from delta-chi2 = 1 after scaling by the reduced chi2 (if > 1)
    lim = chi[i] + max(red, 1.0)
    inside = shifts[chi <= lim]
    sig = (inside.max() - inside.min()) / 2 if len(inside) > 1 else (shifts[1] - shifts[0])
    mod = template(t[m] - tc - shifts[i])
    A = np.vstack([np.ones(m.sum()), 1 - mod]).T / e[m][:, None]
    c, *_ = np.linalg.lstsq(A, f[m] / e[m], rcond=None)
    events.append(dict(n=n, sector=int(np.median(s[m])), t=tc + shifts[i], sig=sig, red_chi2=red, depth_scale=-c[1] / c[0], npts=int(m.sum())))
import collections; print("skipped", collections.Counter(map(str,dbg)).most_common(8)); E_ = np.array([ev['n'] for ev in events]); T = np.array([ev['t'] for ev in events]); S = np.array([ev['sig'] for ev in events])
SEC = np.array([ev['sector'] for ev in events])
def linfit(x, y, w, deg):
    A = np.vander(x, deg + 1, increasing=True)
    W = A / w[:, None]; c, *_ = np.linalg.lstsq(W, y / w, rcond=None)
    cov = np.linalg.inv(W.T @ W); r = y - A @ c
    return c, cov, r
c1, cov1, r1 = linfit(E_.astype(float), T, S, 1)
chi1 = ((r1 / S) ** 2).sum(); dof1 = len(T) - 2
scale = np.sqrt(max(chi1 / dof1, 1))
c2, cov2, r2 = linfit(E_.astype(float), T, S, 2)
quad_sig = abs(c2[2]) / (np.sqrt(cov2[2, 2]) * scale)
Pdot = 2 * c2[2] / c1[1]  # dP/dt (days per day) ~ 2*c2/P
# between-sector spread of mean offsets, and shuffle control
def spread(res, lab):
    ms = [np.average(res[lab == k], weights=1 / S[lab == k] ** 2) for k in np.unique(lab)]
    return float(np.max(ms) - np.min(ms))
sp = spread(r1, SEC)
null = np.array([spread(r1, rng.permutation(SEC)) for _ in range(2000)])
p_sh = float(((null >= sp).sum() + 1) / (len(null) + 1))
per_sector = {}
for k in sorted(set(SEC)):
    m = SEC == k
    per_sector[int(k)] = dict(n_eclipses=int(m.sum()), mean_offset_min=float(np.average(r1[m], weights=1 / S[m] ** 2) * 1440),
                              offset_err_min=float(np.sqrt(1 / (1 / S[m] ** 2).sum()) * scale * 1440),
                              depth_pct=float(depth * np.median([events[i]['depth_scale'] for i in np.where(m)[0]]) * 100),
                              depth_scatter_pct=float(depth * np.std([events[i]['depth_scale'] for i in np.where(m)[0]]) * 100))
# per-sector period: straight line through that sector's eclipses only
per_sector_P = {}
for k in sorted(set(SEC)):
    m = SEC == k
    if m.sum() >= 3:
        c, cov, r = linfit(E_[m].astype(float), T[m], S[m], 1)
        sc = np.sqrt(max(((r / S[m]) ** 2).sum() / max(m.sum() - 2, 1), 1))
        per_sector_P[int(k)] = dict(P=float(c[1]), err=float(np.sqrt(cov[1, 1]) * sc))
gaia = dict(P=4.20517508154702124, err=8.4155260e-05, K1_kms=57.088, ecc=0.0354, source='Gaia DR3 nss_two_body_orbit SB1 (VizieR I/357/tbosb1, Harvard copy)')
out = dict(source=src, sectors=[int(x) for x in sectors], cadence_min=cad, n_eclipses=len(events),
           P=float(c1[1]), P_err=float(np.sqrt(cov1[1, 1]) * scale), T0_btjd=float(c1[0]), depth_pct=float(depth * 100),
           half_width_h=float(half * 24), rms_oc_min=float(np.std(r1) * 1440), median_timing_err_min=float(np.median(S) * 1440),
           chi2_linear=float(chi1), dof=int(dof1), quad_sigma=float(quad_sig), Pdot_s_per_yr=float(Pdot * 86400 * 365.25),
           sector_spread_min=sp * 1440, sector_shuffle_p=p_sh, shuffle_trials=len(null), per_sector=per_sector,
           per_sector_period=per_sector_P, gaia_sb1=gaia,
           gaia_vs_tess_sigma=float(abs(c1[1] - gaia['P']) / np.hypot(np.sqrt(cov1[1, 1]) * scale, gaia['err'])),
           baseline_days=float(T.max() - T.min()))
json.dump(out, open('data/timing.json', 'w'), indent=1)
json.dump(events, open('data/eclipse_times.json', 'w'), indent=1)
json.dump(dict(P_fold=float(P), T0_fold=float(T0), phase=cen[good].tolist(), flux=prof[good].tolist(), half_width_d=float(half)), open('data/template.json', 'w'))
print(json.dumps({k: v for k, v in out.items() if k not in ('per_sector',)}, indent=1))
print(json.dumps(per_sector, indent=1))
