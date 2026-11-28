"""Crumbling-planet search: short-period (0.2-3 d) dips whose depth may change from sector to sector.

Per sector: 30-min bins, 0.5-d running-median detrend (dips clipped in pass 2), upward spikes > 5 sigma
removed, box search (astropy BLS, objective = SNR) on a log-spaced frequency grid shared by all sectors.
Score S(f) = sum over sectors of max(SNR,0)^2 (semi-coherent: a planet whose dips come and go still
adds up wherever it is active). The 5 best periods are refined on all data and measured.

Usage: search_D.py targets.csv out.jsonl sign [inject.csv]
sign=-1 flips each light curve (flux -> 2 - flux) before any processing: the upside-down null.
inject.csv rows (tic, P, t0, dur, depth_mean, depth_sd, tail) multiply a variable-depth, tailed transit
into PDCSAP before anything else.
"""
import sys, json, time, os, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); sys.path.insert(0, '/home/user/work/exo')
import lccache as lc, exolib as X
from astropy.timeseries import BoxLeastSquares
from multiprocessing import Pool

FMIN, FMAX = 1 / 3.0, 5.0
DUR = np.array([0.03, 0.05, 0.08, 0.12])
FREQ = np.exp(np.arange(np.log(FMIN), np.log(FMAX), 0.015 / 27))   # drift < 0.015 d per sector
NPEAK = 5
_MAIN = __name__ == '__main__'
SIGN = int(sys.argv[3]) if _MAIN and len(sys.argv) > 3 else 1
INJ = pd.read_csv(sys.argv[4]) if _MAIN and len(sys.argv) > 4 else None


def transit_model(t, P, t0, dur, depths, tail):
    """Box-ish transit (trapezoid, 20% ingress) of per-transit depth plus an exponential post-egress tail
    of e-folding 'tail' x dur and amplitude 0.3 x depth (a dusty trailing tail, KIC 1255-like)."""
    n = np.round((t - t0) / P).astype(int)
    ph = t - (t0 + n * P)
    d = depths[np.mod(n, len(depths))]
    x = np.abs(ph) / (dur / 2)
    core = np.clip((1 - x) / 0.2 + 1, 0, 1) * (x < 1.2)
    core = np.where(x <= 0.8, 1.0, np.clip((1.0 - x) / 0.2, 0, 1))
    tl = np.where(ph > dur / 2, 0.3 * np.exp(-(ph - dur / 2) / (tail * dur)), 0) if tail > 0 else 0
    return 1 - d * (core + tl)


def noise(y):
    """Per-bin scatter: the larger of the MAD and the point-to-point MAD / sqrt 2 (a running median
    returns the central value on monotonic stretches, so many residuals are exactly 0 and the plain MAD
    can be 0 on smoothly varying stars)."""
    g = np.isfinite(y)
    if g.sum() < 50:
        return np.nan
    a = 1.4826 * np.median(np.abs(y[g] - np.median(y[g])))
    d = np.diff(y[g]); b = 1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2)
    return max(a, b)


def flare_mask(tb, fb):
    """Bins within flares, found in the ORIGINAL orientation (brightenings > 4 sigma, plus 1 bin before
    and 3 after). Masked in the real AND the upside-down run, so flares can neither hide in the real run
    nor turn into fake dips in the null."""
    y0 = 1 - X.detrend(tb, fb, win=0.5)
    s0 = noise(y0)
    m = np.zeros(len(tb), bool)
    if not s0 > 0:
        return m
    for i in np.where(np.isfinite(y0) & (y0 < -4 * s0))[0]:
        m[max(0, i - 1):i + 4] = True
    return m


def sector_series(L, sign):
    t = L['time']; q = L['quality']; f = L['pdcsap_flux']; S = L['sector']
    out = []
    for s in np.unique(S):
        m = S == s
        b = X.bin_sector(t[m], f[m], q[m])
        if b is None:
            continue
        tb, fb, c = b
        p1, p99 = np.nanpercentile(fb, [1, 99])
        if p99 - p1 > 0.2:
            continue                       # broken sector (flux jumps by > 20%, e.g. PDC segments), unmeasured
        fm = flare_mask(tb, fb)
        if sign < 0:
            fb = 2 - fb
        y = 1 - X.detrend(tb, fb, win=0.5)
        y[fm] = np.nan
        sig = noise(y)
        if not sig > 0:
            continue                       # unmeasured sector (no usable scatter)
        y = np.where(np.isfinite(y) & (y < -5 * sig), np.nan, y)   # same upward clip as before, both runs
        # isolated single-bin outliers in either direction (> 10 sigma, both neighbours < 3 sigma): bad cadences,
        # removed identically in both runs (a real transit of >= 0.03 d spans >= 2 bins at its centre)
        z = np.abs(np.nan_to_num(y / sig))
        iso = (z > 10) & (np.r_[0, z[:-1]] < 3) & (np.r_[z[1:], 0] < 3)
        y[iso] = np.nan
        g = np.isfinite(y)
        if g.sum() < 300:
            continue
        out.append((int(s), tb[g], y[g], sig))
    return out


def fold_measure(series, P, t0, dur):
    """Per-transit depths, per-sector depths, secondary, odd/even, tail asymmetry at (P,t0,dur)."""
    T = np.concatenate([s[1] for s in series]); Y = np.concatenate([s[2] for s in series])
    sec = np.concatenate([np.full(len(s[1]), s[0]) for s in series])
    sig = np.median([s[3] for s in series])
    n = np.round((T - t0) / P).astype(int); ph = T - (t0 + n * P)
    intr = np.abs(ph) < dur / 2
    # per-transit depths (dip-positive y)
    ids = np.unique(n[intr]); dep = []; dep_e = []
    for k in ids:
        m = intr & (n == k)
        if m.sum() >= 1:
            dep.append(Y[m].mean()); dep_e.append(sig / np.sqrt(m.sum()))
    dep = np.array(dep); dep_e = np.array(dep_e)
    out = {'n_tr': int(len(dep))}
    if len(dep) < 3:
        return out
    w = 1 / dep_e ** 2; mu = (dep * w).sum() / w.sum(); mu_e = 1 / np.sqrt(w.sum())
    out.update(depth=float(mu), depth_snr=float(mu / mu_e),
               tr_chi2r=float((((dep - mu) / dep_e) ** 2).sum() / (len(dep) - 1)),
               frac_tr_null=float(np.mean(dep < 2 * dep_e)))
    # per-sector depths
    sd = []
    for s in np.unique(sec):
        m = intr & (sec == s)
        if m.sum() >= 3:
            sd.append((int(s), float(Y[m].mean()), float(sig / np.sqrt(m.sum()))))
    out['sec_depths'] = sd
    if len(sd) >= 2:
        a = np.array([x[1] for x in sd]); e = np.array([x[2] for x in sd]); ww = 1 / e ** 2
        m0 = (a * ww).sum() / ww.sum()
        out['sec_chi2r'] = float((((a - m0) / e) ** 2).sum() / (len(a) - 1))
        out['sec_snr_max'] = float((a / e).max()); out['sec_snr_min'] = float((a / e).min())
    # secondary at phase 0.5 (dur-wide box)
    ph2 = np.mod(T - t0 - P / 2 + P / 2, P) - P / 2
    m2 = np.abs(ph2) < dur / 2
    oot = (np.abs(ph) > 1.5 * dur) & (np.abs(ph2) > 1.5 * dur)
    base = np.median(Y[oot]) if oot.sum() > 50 else 0.0
    if m2.sum() > 3:
        out['sec_sigma'] = float((Y[m2].mean() - base) / (sig / np.sqrt(m2.sum())))
    # odd / even (info only: crumbling planets vary)
    od = intr & (n % 2 == 1); ev = intr & (n % 2 == 0)
    if od.sum() > 3 and ev.sum() > 3:
        out['oddeven_sigma'] = float(abs(Y[od].mean() - Y[ev].mean()) / (sig * np.sqrt(1 / od.sum() + 1 / ev.sum())))
    # tail asymmetry: after egress [0.5,2]dur minus before ingress [-2,-0.5]dur (dip-positive)
    post = (ph > 0.5 * dur) & (ph < 2.0 * dur); pre = (ph < -0.5 * dur) & (ph > -2.0 * dur)
    if post.sum() > 5 and pre.sum() > 5:
        out['tail_sigma'] = float((Y[post].mean() - Y[pre].mean()) / (sig * np.sqrt(1 / post.sum() + 1 / pre.sum())))
    # out-of-transit flatness of the fold (chi2r of 50-bin profile excluding transit)
    phase = np.mod(T - t0 + 0.25 * P, P) / P
    bins = np.linspace(0, 1, 51); k = np.digitize(phase, bins) - 1
    mm = np.array([Y[(k == i) & oot].mean() if ((k == i) & oot).sum() > 5 else np.nan for i in range(50)])
    cc = np.array([((k == i) & oot).sum() for i in range(50)])
    gg = np.isfinite(mm)
    out['oot_chi2r'] = float(np.nansum(((mm[gg] - base) / (sig / np.sqrt(cc[gg]))) ** 2) / max(gg.sum() - 1, 1))
    return out


def refine(series, P0, dur):
    """Coherent period refinement over all sectors: maximise box SNR around P0."""
    T = np.concatenate([s[1] for s in series]); Y = np.concatenate([s[2] for s in series])
    span = T.max() - T.min()
    if span < 60:
        return P0, None
    dP = dur * P0 / span / 4
    rng = P0 * 0.01 / 27 * 2 + dur * P0 / 27       # about one single-sector resolution element
    grid = np.arange(P0 - rng, P0 + rng, dP)
    if len(grid) > 3000:
        grid = np.linspace(P0 - rng, P0 + rng, 3000)
    bls = BoxLeastSquares(T, -Y)
    r = bls.power(grid, dur, objective='snr')
    i = np.nanargmax(r.power)
    return float(grid[i]), float(r.transit_time[i])


def one(tic):
    try:
        LC = lc.lightcurve(int(tic), 'tess-spoc')
    except Exception as e:
        return {'tic': int(tic), 'err': repr(e)[:200]}
    if 'time' not in LC or len(LC['time']) == 0:
        return {'tic': int(tic), 'err': 'no TESS-SPOC data'}
    L = {k: np.asarray(LC[k]) for k in ('time', 'quality', 'pdcsap_flux', 'sector')}
    if INJ is not None:
        L = dict(L); f = L['pdcsap_flux'].astype(float)
        for r in INJ[INJ.tic == tic].itertuples():
            rng = np.random.default_rng(int(r.seed))
            dps = np.clip(rng.normal(r.depth_mean, r.depth_sd, 3000), 0, None)
            f = f * transit_model(L['time'], r.P, r.t0, r.dur, dps, r.tail)
        L['pdcsap_flux'] = f
    ser = sector_series(L, SIGN)
    if not ser:
        return {'tic': int(tic), 'err': 'no usable sectors'}
    S = np.zeros(len(FREQ)); best_dur = np.zeros(len(FREQ))
    for s, t, y, sig in ser:
        bls = BoxLeastSquares(t, -y, dy=np.full(len(t), sig))
        r = bls.power(1 / FREQ, DUR, objective='snr')
        p = np.where(r.depth > 0, np.maximum(r.power, 0), 0)
        S += p ** 2
    # peaks: strongest, then mask +-0.2% of each found period and its 1/2, 2x
    order = np.argsort(-S); peaks = []
    for i in order:
        P = 1 / FREQ[i]
        if any(abs(P / q - rr) < 0.01 * rr for q in [x['P0'] for x in peaks] for rr in (0.5, 1, 2, 1 / 3, 3)):
            continue
        peaks.append({'P0': float(P), 'S': float(S[i])})
        if len(peaks) >= NPEAK:
            break
    out = {'tic': int(tic), 'err': None, 'nsec': len(ser), 'Smax': float(S.max()), 'Smed': float(np.median(S)),
           'sig_med': float(np.median([x[3] for x in ser])), 'peaks': []}
    T = np.concatenate([s[1] for s in ser]); Y = np.concatenate([s[2] for s in ser])
    for pk in peaks:
        # best duration and epoch on all data at P0 (coherent within tolerance), then refine
        bls = BoxLeastSquares(T, -Y)
        r = bls.power(np.array([pk['P0']]), DUR, objective='snr')
        # choose duration via per-duration snr
        snrs = [BoxLeastSquares(T, -Y).power(np.array([pk['P0']]), d, objective='snr').power[0] for d in DUR]
        dur = float(DUR[int(np.nanargmax(snrs))])
        P, t0 = refine(ser, pk['P0'], dur)
        if t0 is None:
            t0 = float(r.transit_time[0])
        m = fold_measure(ser, P, t0, dur)
        pk.update(P=P, t0=t0, dur=dur, **m)
        out['peaks'].append(pk)
    return out


if __name__ == '__main__':
    tics = [int(x) for x in pd.read_csv(sys.argv[1]).ID]
    if INJ is not None:
        tics = sorted(set(INJ.tic))
    out = open(sys.argv[2], 'w'); t = time.time()
    with Pool(int(os.environ.get('NPROC', 3))) as p:
        for i, r in enumerate(p.imap_unordered(one, tics, chunksize=2)):
            out.write(json.dumps(r, default=float) + '\n'); out.flush()
            if i % 200 == 0:
                print(i, time.time() - t, flush=True)
    out.close()
