"""Eclipse-timing (ETV) search on FULL-FRAME light curves (TTS-0074 etv2.py adapted: TESS-SPOC FFI, else QLP;
cadence-aware template and thresholds). One EB at a time, data from lccache.

Steps per star (all cheap, in order):
  1. load all 2-min sectors (QUALITY == 0, PDCSAP), normalise per sector
  2. period check (Carousel lesson): fold at the catalogue period, compare odd vs even
     primaries and the phase-0.5 eclipse; halve or double the period if needed, then
     search the whole phase for the real secondary eclipse
  3. time every eclipse with a template fit, centred on its own previous time (3 passes)
  4. bin per sector, compare a straight line with a sine (wobble) and a parabola
Null ("noise ceiling") and injections are in null.py.
"""
import sys, warnings
import numpy as np
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc


SRC_PREF = ('tess-spoc', 'qlp')   # per sector: TESS-SPOC full-frame light curve if there is one, else QLP
TPL_CAD = [None]                   # cadence (days) of the data the current template was built from


def _sector_arrays(d, src):
    g = d.good()
    if 'time' not in g or len(g['time']) == 0: return {}
    col = 'pdcsap_flux' if src == 'tess-spoc' else 'sap_flux'
    t = np.asarray(g['time'], float); f = np.asarray(g[col], float); s = np.asarray(g['sector'], int)
    m = np.isfinite(t) & np.isfinite(f) & (f > 0)
    out = {}
    for sc in np.unique(s[m]):
        k = m & (s == sc)
        out[int(sc)] = (t[k], f[k])
    return out


def load(tic, min_pts=300, sectors=None, return_src=False):
    """Full-frame light curves: per sector TESS-SPOC (PDCSAP) if present, else QLP (SAP flux).
    Per-point errors = robust point-to-point scatter of that sector (neither file gives
    comparable errors), so both sources are weighted the same way."""
    per = {}
    for src in SRC_PREF:
        try:
            d = lc.lightcurve(int(tic), src, sectors=sectors)
        except Exception:
            continue
        for sc, v in _sector_arrays(d, src).items():
            if sc not in per: per[sc] = (src,) + v
    T, F, E, S = [], [], [], []; used = {}
    for sc in sorted(per):
        src, t, f = per[sc]
        if len(t) < min_pts: continue
        f = f / np.nanmedian(f)
        sig = 1.4826 * np.median(np.abs(np.diff(f) - np.median(np.diff(f)))) / np.sqrt(2)
        if not np.isfinite(sig) or sig <= 0: continue
        T.append(t); F.append(f); E.append(np.full(len(t), sig)); S.append(np.full(len(t), sc)); used[sc] = src
    if not T: return None
    t, f, e, s = map(np.concatenate, (T, F, E, S))
    o = np.argsort(t)
    out = (t[o], f[o], e[o], s[o], {'tic': int(tic), 'sources': used})
    return out


def phase(t, P, t0):
    return ((t - t0) / P) % 1.0


def box_depth(t, f, P, tc, half):
    """mean depth inside |t - tc - kP| < half relative to flanks; returns (depth, err, n_in)."""
    x = ((t - tc) / P + 0.5) % 1 - 0.5
    x = x * P
    inn = np.abs(x) < half
    fl = (np.abs(x) > 1.5 * half) & (np.abs(x) < 3.5 * half)
    if inn.sum() < 10 or fl.sum() < 10: return np.nan, np.nan, int(inn.sum())
    a = np.median(f[fl]) - np.median(f[inn])
    sc = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2)
    return a, sc * np.sqrt(1 / inn.sum() + 1 / fl.sum()), int(inn.sum())


def per_eclipse_depths(t, f, P, tc, half):
    """depth of every single eclipse (cycle number, depth); used for odd/even."""
    n = np.round((t - tc) / P)
    out = []
    for k in np.unique(n):
        c = tc + k * P
        w = np.abs(t - c) < 3.5 * half
        if w.sum() < 8: continue
        x = t[w] - c
        inn = np.abs(x) < 0.5 * half; fl = np.abs(x) > 1.5 * half
        if inn.sum() < 2 or fl.sum() < 4: continue
        out.append((k, np.median(f[w][fl]) - np.median(f[w][inn])))
    return np.array(out).reshape(-1, 2)


def period_check(t, f, P, t0, half):
    """Carousel lesson. Returns dict with decision 'keep' | 'double' | 'halve' and numbers.

    odd/even: primaries at even vs odd cycle numbers. If they differ (> 5 sigma from the
    scatter of single eclipses), the true period is 2P.
    phase-0.5: if the eclipse at phase 0.5 is as deep as the primary (< 3 sigma, ratio
    within 10%) and there is a further dip at another phase of P/2, or if nothing else is
    seen, the true period may be P/2: compare odd/even at P/2 first (it must then show
    them equal), else keep P.
    """
    r = {'P_cat': P}
    d = per_eclipse_depths(t, f, P, t0, half)
    if len(d) < 4:
        r['decision'] = 'unmeasured'; r['why'] = 'fewer than 4 primary eclipses'; return r
    odd = d[d[:, 0] % 2 == 1, 1]; even = d[d[:, 0] % 2 == 0, 1]
    if len(odd) < 2 or len(even) < 2:
        r['decision'] = 'unmeasured'; r['why'] = 'too few odd or even eclipses'; return r
    so = np.std(odd, ddof=1) / np.sqrt(len(odd)); se = np.std(even, ddof=1) / np.sqrt(len(even))
    diff = np.median(odd) - np.median(even); sig = np.hypot(so, se) + 1e-9
    r.update(oe_sigma=float(abs(diff) / sig), d_odd=float(np.median(odd)), d_even=float(np.median(even)))
    ratio_oe = min(abs(np.median(odd)), abs(np.median(even))) / max(abs(np.median(odd)), abs(np.median(even)), 1e-9)
    r['oe_ratio'] = float(ratio_oe)
    if r['oe_sigma'] > 5 and ratio_oe < 0.9:
        r['decision'] = 'double'; r['why'] = f'odd and even primaries differ ({r["oe_sigma"]:.1f} sigma)'
        return r
    # the phase-0.5 eclipse
    d5s = per_eclipse_depths(t, f, P, t0 + 0.5 * P, half)
    d0 = np.median(d[:, 1]); r['d0'] = float(d0)
    if len(d5s) >= 2 and d0 > 0:
        d5 = np.median(d5s[:, 1]); r['d05'] = float(d5)
        sg = np.hypot(np.std(d[:, 1], ddof=1) / np.sqrt(len(d)), np.std(d5s[:, 1], ddof=1) / np.sqrt(len(d5s)))
        r['p05_sigma'] = float(abs(d5 - d0) / (sg + 1e-9))
        if d5 / d0 > 0.9 or r['p05_sigma'] < 3:
            # equal eclipses at phase 0 and 0.5: either twins in a circular orbit, or the true
            # period is P/2. P/2 is adopted only if a separate dip shows up at P/2 (Carousel).
            sp, sd, snr = find_secondary(t, f, P / 2, t0, half)
            r.update(half_sec_phase=float(sp), half_sec_snr=float(snr))
            if snr > 10:
                r['decision'] = 'halve'; r['why'] = 'phase 0 and 0.5 eclipses equal and a separate dip at P/2'
                return r
            r['decision'] = 'keep'; r['twin'] = True
            r['why'] = 'phase 0 and 0.5 eclipses equal, no other dip: twins (or P/2, timing unaffected)'
            return r
    r['decision'] = 'keep'; r['why'] = 'odd/even equal, phase-0.5 eclipse differs or absent'
    return r


def find_secondary(t, f, P, t0, half, nph=400):
    """box search over phase for the deepest dip other than the primary; returns (phase, depth, snr)."""
    best = (np.nan, 0.0, 0.0)
    ph = phase(t, P, t0)
    sc = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2)
    hw = half / P
    for p in np.linspace(0, 1, nph, endpoint=False):
        dp = (ph - p + 0.5) % 1 - 0.5
        if min(abs(p), abs(1 - p)) < 3 * hw: continue
        inn = np.abs(dp) < 0.5 * hw
        fl = (np.abs(dp) > 1.5 * hw) & (np.abs(dp) < 4 * hw)
        if inn.sum() < 10: continue
        dep = np.median(f[fl]) - np.median(f[inn])
        snr = dep / (sc * np.sqrt(1 / inn.sum() + 1 / max(fl.sum(), 1)))
        if snr > best[2]: best = (p, dep, snr)
    return best


# ---------------------------------------------------------------- timing
def fold_template(t, f, centres, half, nb=100):
    """template from eclipses aligned on their measured centres."""
    X, Y = [], []
    for c in centres:
        w = np.abs(t - c) < 1.6 * half
        X.append(t[w] - c); Y.append(f[w])
    x = np.concatenate(X); y = np.concatenate(Y)
    bins = np.linspace(-1.6 * half, 1.6 * half, nb + 1)
    k = np.digitize(x, bins) - 1
    yy = np.array([np.median(y[k == i]) if np.sum(k == i) > 5 else np.nan for i in range(nb)])
    xc = 0.5 * (bins[1:] + bins[:-1]); g = np.isfinite(yy)
    return xc[g], yy[g]


def local_norm(t, f, tc, half):
    w = np.abs(t - tc) < 3 * half
    oot = w & (np.abs(t - tc) > 1.2 * half)
    if oot.sum() < 6: return None
    p = np.polyfit(t[oot] - tc, f[oot], 1)
    return w, f / np.polyval(p, t - tc)


def time_fit(tt, ff, ee, tx, ty, tc0, half):
    cad = np.median(np.diff(tt)) if len(tt) > 3 else 0.0
    tc_ = TPL_CAD[0] or cad
    sub = np.linspace(-0.4, 0.4, 5) * cad if cad > 1.5 * tc_ else np.zeros(1)   # integrate over a long exposure
    def model(p):
        dt, a = p
        y = np.mean([np.interp(tt + u - tc0 - dt, tx, ty, left=1.0, right=1.0) for u in sub], axis=0)
        return 1 - a * (1 - y)
    r = lambda p: (ff - model(p)) / ee
    best = None
    for d0 in np.linspace(-0.3 * half, 0.3 * half, 7):
        try:
            s = least_squares(r, [d0, 1.0], x_scale=[half * 0.05, 0.1])
            if best is None or s.cost < best.cost: best = s
        except Exception:
            pass
    s = best
    cov = np.linalg.pinv(s.jac.T @ s.jac)
    chi2r = 2 * s.cost / max(len(ff) - 2, 1)
    err = np.sqrt(np.diag(cov)) * np.sqrt(max(chi2r, 1))
    return s.x[0], err[0], s.x[1], err[1], chi2r


def segments(t, f, e, P, tc0, half, guess=None):
    """normalised data around each covered eclipse; guess = {cycle: centre} from a previous pass."""
    n = np.round((t - tc0) / P)
    segs = []
    for k in np.unique(n):
        tc = guess.get(k, tc0 + k * P) if guess else tc0 + k * P
        r = local_norm(t, f, tc, half)
        if r is None: continue
        w, fn = r
        x = t[w] - tc
        dtc = np.median(np.diff(t[w])) if w.sum() > 3 else 2 / 1440
        if (np.abs(x) < half).sum() < 0.7 * (2 * half / dtc): continue
        if (x < -0.3 * half).sum() < 3 or (x > 0.3 * half).sum() < 3: continue
        segs.append((k, tc, t[w], fn[w], e[w]))
    return segs


def measure(t, f, e, P, tc0, half, passes=3):
    """3 passes: each eclipse fitted in a window centred on its own previous time."""
    guess = None; out = None
    for _ in range(passes):
        segs = segments(t, f, e, P, tc0, half, guess)
        if len(segs) < 6: return None
        cads = np.array([np.median(np.diff(g[2])) for g in segs])
        fine = cads < 1.5 * cads.min()
        use = [g for g, k in zip(segs, fine) if k] if fine.sum() >= 3 else segs
        TPL_CAD[0] = float(np.median([np.median(np.diff(g[2])) for g in use]))
        cen = [g[1] for g in use]
        TT = np.concatenate([g[2] for g in use]); FF = np.concatenate([g[3] for g in use])
        nb = int(np.clip(3.2 * half / TPL_CAD[0] * 1.5, 20, 100))
        tx, ty = fold_template(TT, FF, cen, half, nb=nb)
        rows = []
        for k, tc, tt, ff, ee in segs:
            w = np.abs(tt - tc) < 1.5 * half
            try:
                dt, sdt, a, sa, c2 = time_fit(tt[w], ff[w], ee[w], tx, ty, tc, half)
            except Exception:
                continue
            if not np.isfinite(sdt) or sdt <= 0: continue
            rows.append((k, tc + dt, sdt, a, sa, c2))
        out = np.array(rows)
        if len(out) < 6: return None
        guess = {int(r[0]): r[1] for r in out}
    return out, (tx, ty)


def refine(out):
    k, T, s = out[:, 0], out[:, 1], out[:, 2]
    w = 1 / s ** 2; A = np.vstack([np.ones_like(k), k]).T
    good = np.ones(len(k), bool)
    for _ in range(4):
        sw = np.sqrt(np.where(good, w, 0))
        c, *_ = np.linalg.lstsq(A * sw[:, None], T * sw, rcond=None)
        res = T - A @ c
        mad = 1.4826 * np.median(np.abs(res[good] - np.median(res[good])))
        good = (np.abs(res) < 5 * max(mad, 1e-6) + 3 * s) & (out[:, 5] < 50) & (out[:, 3] > 0.3) & (out[:, 3] < 3)
    return c, res, good


def time_eclipse(t, f, e, s, P, tc0, half):
    m = measure(t, f, e, P, tc0, half)
    if m is None: return None
    out, tpl = m
    c, oc, good = refine(out)
    # re-measure with refined ephemeris
    m = measure(t, f, e, c[1], c[0], half)
    if m is None: return None
    out, tpl = m
    c, oc, good = refine(out)
    sec = np.array([s[np.argmin(np.abs(t - x))] for x in out[:, 1]])
    return dict(out=out, oc=oc, good=good, sec=sec, eph=c, tpl=np.vstack(tpl))


# ---------------------------------------------------------------- per-sector O-C and scores
def binned(T, oc, sig, sec, good):
    rows = []
    for sc in np.unique(sec[good]):
        k = good & (sec == sc)
        if k.sum() < 1: continue
        w = 1 / sig[k] ** 2
        m = np.average(oc[k], weights=w); e = 1 / np.sqrt(w.sum())
        if k.sum() >= 3: e = max(e, np.std(oc[k], ddof=1) / np.sqrt(k.sum()))
        rows.append((sc, np.average(T[k], weights=w), m, e, k.sum()))
    return np.array(rows).reshape(-1, 5)


def chi_models(TT, y, e, Pmin=40, nP=800):
    X1 = np.vstack([np.ones_like(TT), TT - TT.mean()]).T
    c1, *_ = np.linalg.lstsq(X1 / e[:, None], y / e, rcond=None); chi_lin = np.sum(((y - X1 @ c1) / e) ** 2)
    X2 = np.column_stack([X1, (TT - TT.mean()) ** 2])
    c2, *_ = np.linalg.lstsq(X2 / e[:, None], y / e, rcond=None); chi_q = np.sum(((y - X2 @ c2) / e) ** 2)
    span = TT.max() - TT.min(); best = (np.inf, np.nan, np.nan)
    for P in np.exp(np.linspace(np.log(Pmin), np.log(max(3 * span, Pmin * 1.5)), nP)):
        X = np.column_stack([X1, np.sin(2 * np.pi * TT / P), np.cos(2 * np.pi * TT / P)])
        c, *_ = np.linalg.lstsq(X / e[:, None], y / e, rcond=None)
        chi = np.sum(((y - X @ c) / e) ** 2)
        if chi < best[0]: best = (chi, P, np.hypot(c[2], c[3]))
    res = y - X1 @ c1
    return dict(chi_lin=chi_lin, chi_q=chi_q, chi_sin=best[0], P_sin=best[1], A_sin=best[2],
                ptp=float(np.ptp(res)), nbin=len(y), mede=float(np.median(e)))
