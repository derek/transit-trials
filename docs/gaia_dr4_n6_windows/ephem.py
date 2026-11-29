"""Measure a linear timing (ephemeris) and its error for every periodic case, from the TESS light curves.

In plain words: to say which Gaia snapshots of 2014-2020 fell inside a dip, we need the dip's schedule
(a start time T0 and a period P) and how sure we are of it. The case files give a period, but most do not
give its error bar. So this script measures it the same way for every case:

1. Light curves from the shared cache (lccache): for each TESS sector the best source available
   (SPOC 2-minute, else SPOC full-frame, else QLP full-frame), binned to 10 minutes.
2. Each sector is flattened with a running median that skips the dips (and, for eclipsing stars,
   the second eclipse). Single-bin spikes (more than 6 sigma from the median of their 7 neighbours)
   are dropped; a dip lasting many bins follows its neighbours and is kept. A sector whose scatter
   is more than 5 times the median sector's is dropped as broken (listed in the output).
3. A trapezoid (flat-bottomed dip with sloped edges) is fitted to the folded light curve: depth,
   length (T14) and edge length.
4. The dip's time is measured separately in each TESS sector (a weak sector is merged with the next
   until the dip stands at least 7 sigma above the noise), with the dip's shape fixed and its depth
   free in each group (dilution and eclipse depths differ between sectors). The error of each group's
   time comes from where the fit gets worse by chi-square 1.
5. A straight line through the group times gives T0 and P with their errors and covariance. If the
   season times scatter more than their error bars (red noise, or eclipse-timing swings in a triple),
   the errors are scaled up by the square root of the reduced chi-square, never down.

Usage: python3 ephem.py inputs.yaml out.json [CASE ...]
"""
import json, math, sys, time

import numpy as np
import yaml

sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc  # noqa: E402

SOURCES = ('spoc2min', 'tess-spoc', 'qlp')
BIN_D = 10 / 1440.
SEASON_GAP_D = 60.
MIN_GROUP_SNR = 7.0


def trapezoid(dt, depth, t14, f_edge):
    """Fractional dimming at time offset dt (days) from mid-dip. f_edge = edge length / T14 (0 < f <= 0.5)."""
    a = np.abs(np.asarray(dt, float))
    half = t14 / 2.
    edge = max(f_edge, 1e-3) * t14
    out = np.where(a <= half - edge, depth, np.where(a < half, depth * (half - a) / edge, 0.0))
    return out


def _get(tic, src):
    for k in range(6):
        try:
            return lc.lightcurve(tic, src, workers=2)
        except lc.FetchError:
            if k == 5:
                raise
            time.sleep(10 * (k + 1))


def load(tic, sources=SOURCES, lc_file=None):
    """Binned (t, f, sector, source) using, per sector, the first source in `sources` that has it.
    lc_file: a case's own photometry csv (sector, BTJD, rel_flux), for stars with no pipeline light curve."""
    per = {}
    used = {}
    if lc_file:
        import pandas as pd
        d = pd.read_csv(lc_file)
        for s, g in d.groupby('sector'):
            t = g['BTJD'].to_numpy(float); f = g['rel_flux'].to_numpy(float)
            ok = np.isfinite(t) & np.isfinite(f) & (f > 0)
            if ok.sum() >= 50:
                per[int(s)] = (t[ok], f[ok] / np.median(f[ok])); used[int(s)] = 'case-file'
        sources = ()
    if sources == ('tesscut',):
        # same simple photometry as searches/TTS-0041/scripts/s05_tesscut.py: 3x3 pixels round the brightest
        # pixel within 1 px of the cutout centre, background = median of the faintest half of pixels more than
        # 4 px out, quality == 0; not corrected for crowding
        from astropy.io import fits
        for s, p in sorted(lc.tesscut(int(tic), size=15).items()):
            with fits.open(p) as h:
                d = h[1].data
                t = np.asarray(d['TIME'], float); fl = d['FLUX'].astype(float); q = d['QUALITY']
            n = fl.shape[1]; c = n // 2
            yy, xx = np.mgrid[:n, :n]
            med = np.nanmedian(fl, axis=0)
            sub = med[c - 1:c + 2, c - 1:c + 2]
            j = np.unravel_index(np.nanargmax(sub), sub.shape); cy, cx = c - 1 + j[0], c - 1 + j[1]
            ap = (abs(yy - cy) <= 1) & (abs(xx - cx) <= 1)
            far = np.hypot(yy - c, xx - c) > 4
            bk = np.nanmedian(fl[:, far & (med <= np.nanmedian(med[far]))], axis=1)
            f = np.nansum(fl[:, ap], axis=1) - bk * ap.sum()
            ok = np.isfinite(t) & np.isfinite(f) & (f > 0) & (q == 0)
            if ok.sum() >= 50:
                per[int(s)] = (t[ok], f[ok] / np.median(f[ok])); used[int(s)] = 'tesscut-3x3'
        sources = ()
    for src in sources:
        try:
            d = _get(tic, src)
        except Exception as e:  # outage: that source is unmeasured, try the next
            used.setdefault('_errors', []).append(f'{src}: {e!r}'[:200])
            continue
        g = d.good()
        if 'time' not in g or len(g['time']) == 0:   # no sector from this pipeline
            continue
        fcol = next((c for c in ('pdcsap_flux', 'kspsap_flux', 'det_flux', 'sap_flux') if c in g), None)
        if fcol is None:
            continue
        t = np.asarray(g['time'], float); f = np.asarray(g[fcol], float)
        sec = np.asarray(g['sector'], int) if 'sector' in g else np.zeros(len(t), int)
        ok = np.isfinite(t) & np.isfinite(f) & (f > 0)
        for s in np.unique(sec[ok]):
            if s in per:
                continue
            m = ok & (sec == s)
            if m.sum() < 50:
                continue
            per[int(s)] = (t[m], f[m] / np.nanmedian(f[m]))
            used[int(s)] = src
    T, F, S = [], [], []
    for s in sorted(per):
        t, f = per[s]
        edges = np.arange(t.min(), t.max() + BIN_D, BIN_D)
        idx = np.digitize(t, edges)
        cnt = np.bincount(idx, minlength=len(edges) + 1)
        sm = np.bincount(idx, weights=f, minlength=len(edges) + 1)
        st = np.bincount(idx, weights=t, minlength=len(edges) + 1)
        k = cnt > 0
        T.append(st[k] / cnt[k]); F.append(sm[k] / cnt[k]); S.append(np.full(k.sum(), s))
    if not T:
        return None
    return dict(t=np.concatenate(T), f=np.concatenate(F), sector=np.concatenate(S), used=used)


def in_mask(t, eph_list, pad=1.0):
    m = np.zeros(len(t), bool)
    for (P, T0, t14) in eph_list:
        ph = ((t - T0) / P + 0.5) % 1 - 0.5
        m |= np.abs(ph * P) < pad * t14
    return m


def flatten(t, f, sector, mask, window):
    """Running median per sector over `window` days, using only points outside `mask`."""
    out = np.full(len(f), np.nan)
    for s in np.unique(sector):
        k = np.where(sector == s)[0]
        tt, ff, mm = t[k], f[k], mask[k]
        good_t, good_f = tt[~mm], ff[~mm]
        if len(good_t) < 20:
            continue
        lo = np.searchsorted(good_t, tt - window / 2)
        hi = np.searchsorted(good_t, tt + window / 2)
        base = np.array([np.median(good_f[a:b]) if b - a >= 5 else np.nan for a, b in zip(lo, hi)])
        out[k] = ff / base
    return out


def despike(t, r, sector, k=6.0, n=7):
    """Drop single-bin spikes: points more than k robust sigma from the median of their n neighbours
    (same sector). A dip lasting many bins follows its neighbours and is kept."""
    from scipy.ndimage import median_filter
    keep = np.ones(len(r), bool)
    for s in np.unique(sector):
        i = np.where(sector == s)[0]
        med = median_filter(r[i], size=n, mode='nearest')
        d = r[i] - med
        sd = robust_sd(d)
        keep[i] = np.abs(d) <= k * sd
    return t[keep], r[keep], sector[keep]


def robust_sd(x):
    x = x[np.isfinite(x)]
    return 1.4826 * float(np.median(np.abs(x - np.median(x)))) if len(x) else math.nan


def fold_fit(t, r, P, T0, t14, depth):
    """Trapezoid fit to the folded, flattened light curve (r = 1 - flux). Grid over T14 and edge
    fraction, linear depth, small shift of T0. Returns depth, t14, f_edge, dT0."""
    sd = robust_sd(r)
    ph = ((t - T0) / P + 0.5) % 1 - 0.5
    dt = ph * P
    near = np.abs(dt) < 2.5 * t14
    dt, rr = dt[near], r[near]
    # bin the fold (400 bins over +-2.5 T14) to keep the grid fast; weights = points per bin
    edges = np.linspace(-2.5 * t14, 2.5 * t14, 401)
    idx = np.clip(np.digitize(dt, edges) - 1, 0, 399)
    n = np.bincount(idx, minlength=400).astype(float)
    sr = np.bincount(idx, weights=rr, minlength=400)
    k = n > 0
    xb = (0.5 * (edges[1:] + edges[:-1]))[k]; yb = sr[k] / n[k]; wb = n[k]
    best = None
    for s in np.linspace(-0.3 * t14, 0.3 * t14, 61):
        for w in t14 * np.linspace(0.6, 1.6, 41):
            for fe in (0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5):
                m = trapezoid(xb - s, 1.0, w, fe)
                mm = float((wb * m) @ m)
                if mm <= 0:
                    continue
                d = float((wb * m) @ yb) / mm
                chi = float((wb * (yb - d * m) ** 2).sum())
                if best is None or chi < best[0]:
                    best = (chi, d, w, fe, s)
    chi, d, w, fe, s = best
    return dict(depth=d, t14=w, f_edge=fe, dT0=s, sd=sd)


def groups_by_season(t, sector):
    secs = sorted(set(sector.tolist()))
    tm = {s: (t[sector == s].min(), t[sector == s].max()) for s in secs}
    out, cur = [], [secs[0]]
    for s in secs[1:]:
        if tm[s][0] - tm[cur[-1]][1] > SEASON_GAP_D:
            out.append(cur); cur = [s]
        else:
            cur.append(s)
    out.append(cur)
    return out


def time_shift(t, r, sd, P, T0, shape, span):
    """Best common shift of all dips in (t, r) against the schedule, and its 1-sigma error (delta chi2 = 1)."""
    depth, t14, fe = shape['depth'], shape['t14'], shape['f_edge']
    E = np.round((t - T0) / P)
    dt = t - (T0 + E * P)
    near = np.abs(dt) < t14 + span
    if near.sum() < 5:
        return None
    dt, rr = dt[near], r[near]
    sd = np.broadcast_to(sd, r.shape)[near]
    grid = np.linspace(-span, span, 801)
    iv = 1 / sd ** 2
    chi = []
    for g in grid:   # depth free in each group: dilution and eclipse depth differ between sectors and years
        m = trapezoid(dt - g, 1.0, t14, fe)
        mm = float((iv * m) @ m)
        d = max(float((iv * m) @ rr) / mm, 0.0) if mm > 0 else 0.0
        chi.append(float((iv * (rr - d * m) ** 2).sum()))
    chi = np.array(chi)
    chi0 = float((((rr) / sd) ** 2).sum())
    i = int(np.argmin(chi))
    snr = math.sqrt(max(chi0 - chi[i], 0.0))
    if i in (0, len(grid) - 1):
        return dict(shift=float(grid[i]), err=math.nan, snr=snr, edge=True)
    # error: where chi2 rises by 1 on each side (fine grid, linear interpolation)
    lo = i
    while lo > 0 and chi[lo] - chi[i] < 1:
        lo -= 1
    hi = i
    while hi < len(grid) - 1 and chi[hi] - chi[i] < 1:
        hi += 1
    err = max((grid[hi] - grid[lo]) / 2, (grid[1] - grid[0]))
    E_in = np.unique(E[near][np.abs(dt) < t14 / 2])   # dt is already the near-dip subset here
    return dict(shift=float(grid[i]), err=float(err), snr=snr, edge=False, n_dips=int(len(E_in)),
                epoch_mean=float(np.mean(np.round((t[near] - T0) / P))))


def measure(sig, data, mask_ephs):
    """Measure one dip/eclipse. sig: dict(P, T0, t14_h, depth). Returns ephemeris + errors."""
    P, T0 = float(sig['P']), float(sig['T0'])
    t14 = float(sig['t14_h']) / 24.
    t, f, sector = data['t'], data['f'], data['sector']
    window = max(0.75, 4 * t14)
    mask = in_mask(t, mask_ephs, pad=1.0)
    fl = flatten(t, f, sector, mask, window)
    ok = np.isfinite(fl)
    t, r, sector = t[ok], 1 - fl[ok], sector[ok]
    t, r, sector = despike(t, r, sector)
    # drop broken sectors: out-of-dip scatter more than 5 times the median sector's
    oot0 = ~in_mask(t, mask_ephs, 1.0)
    ssd = {s: robust_sd(r[(sector == s) & oot0]) for s in np.unique(sector)}
    med_sd = float(np.nanmedian(list(ssd.values())))
    bad = [s for s, v in ssd.items() if not np.isfinite(v) or v > 5 * med_sd]
    if bad:
        k = ~np.isin(sector, bad)
        t, r, sector = t[k], r[k], sector[k]
    sd_all = robust_sd(r[~in_mask(t, mask_ephs, 1.0)])
    shape = fold_fit(t, r, P, T0, t14, sig.get('depth'))
    T0 = T0 + shape['dT0']
    # per-sector noise (sectors differ), used for the chi-square
    sd = np.empty(len(r))
    oot = ~in_mask(t, mask_ephs, 1.0)
    for s in np.unique(sector):
        k = sector == s
        v = robust_sd(r[k & oot])
        sd[k] = v if np.isfinite(v) and v > 0 else sd_all
    span = min(max(0.5 * shape['t14'], 0.3), 0.1 * P)   # first pass: wide, in case the starting period is rough
    for it in range(4):
        if it:
            shape = fold_fit(t, r, P, T0, shape['t14'], None)
            T0 = T0 + shape['dT0']
        # base unit = one sector; weak sectors are merged with the next until the dip reaches MIN_GROUP_SNR
        seasons = [[s] for s in sorted(set(sector.tolist()))]
        # merge seasons until each group's dip is >= MIN_GROUP_SNR
        groups, cur = [], []
        for g in seasons:
            cur = cur + g
            k = np.isin(sector, cur)
            m = time_shift(t[k], r[k], sd[k], P, T0, shape, span)
            if m is not None and m['snr'] >= MIN_GROUP_SNR and not m['edge']:
                m['sectors'] = list(cur); groups.append(m); cur = []
        if cur and groups:  # leftover weak seasons join the last group
            last = groups.pop()
            k = np.isin(sector, last['sectors'] + cur)
            m = time_shift(t[k], r[k], sd[k], P, T0, shape, span)
            if m is not None and not m['edge']:
                m['sectors'] = last['sectors'] + cur; groups.append(m)
            else:
                groups.append(last)
        if len(groups) < 2:
            return dict(measured=False, why=f'only {len(groups)} season group(s) with the dip at >= {MIN_GROUP_SNR} sigma',
                        shape=shape, sources=sorted(set(data['used'][s] for s in data['used'] if isinstance(s, int))))
        E = np.array([g['epoch_mean'] for g in groups])
        tc = np.array([T0 + e * P + g['shift'] for e, g in zip(E, groups)])
        w = 1 / np.array([g['err'] for g in groups]) ** 2
        Eref = float(np.round(np.sum(w * E) / np.sum(w)))
        A = np.vstack([np.ones_like(E), E - Eref]).T
        cov = np.linalg.inv(A.T @ (A * w[:, None]))
        beta = cov @ (A.T @ (w * tc))
        res = tc - A @ beta
        dof = len(E) - 2
        chi2r = float((res ** 2 * w).sum() / dof) if dof > 0 else math.nan
        scale = max(1.0, chi2r) if dof > 0 else 1.0
        # beta[0] is the dip time at epoch Eref (least correlated with P); renumber epochs from there
        T0, P = float(beta[0]), float(beta[1])
        span = max(0.25 * shape['t14'], 1 / 24., 5 * math.sqrt(cov[0, 0] * scale))
    cov_s = cov * scale
    return dict(measured=True, P=P, T0=T0, sig_P=math.sqrt(cov_s[1, 1]), sig_T0=math.sqrt(cov_s[0, 0]),
                cov_T0_P=float(cov_s[0, 1]), chi2_red=chi2r, n_groups=len(groups), scale=scale,
                oc_min=[float(x * 1440) for x in res], oc_err_min=[float(g['err'] * 1440) for g in groups],
                group_sectors=[g['sectors'] for g in groups], group_snr=[g['snr'] for g in groups],
                shape=shape, sd_bin10=sd_all,
                sources=sorted(set(data['used'][s] for s in data['used'] if isinstance(s, int))),
                dropped_sectors=[int(x) for x in bad],
                sectors=sorted(int(s) for s in set(sector.tolist())),
                t_first=float(t.min()), t_last=float(t.max()))


def main(inp, outp, only=None):
    cases = yaml.safe_load(open(inp))['cases']
    try:
        out = json.load(open(outp))
    except Exception:
        out = {}
    for c in cases:
        if only and c['case'] not in only:
            continue
        if not c.get('signals'):
            continue
        data = load(c['tic'], sources=tuple(c.get('sources', SOURCES)), lc_file=c.get('lc_file'))
        if data is None:
            out[c['case']] = dict(error='no light curve'); continue
        allmask = [(s['P'], s['T0'], s['t14_h'] / 24.) for s in c['signals']]
        res = {}
        for s in c['signals']:
            try:
                m = measure(s, data, allmask)
            except Exception as e:
                m = dict(measured=False, why=repr(e)[:300])
            res[s['name']] = m
            print(c['case'], s['name'], {k: m.get(k) for k in ('measured', 'P', 'sig_P', 'T0', 'sig_T0', 'chi2_red', 'n_groups', 'why')},
                  'shape', {k: round(v, 5) for k, v in m.get('shape', {}).items()}, flush=True)
        out[c['case']] = res
        json.dump(out, open(outp, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:] or None)
