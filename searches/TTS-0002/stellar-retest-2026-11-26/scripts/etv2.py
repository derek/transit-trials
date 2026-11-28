"""Re-test ETV pipeline: same timing method as the 2026-11-24 search (etv.py: template fit of
shift + depth scale per eclipse, local linear normalisation), wrapped so the same code runs on
(a) real eclipses, (b) fake eclipses injected into the star's own light curve, (c) pure white noise."""
import numpy as np, glob, warnings, pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
import sys; sys.path.insert(0, '/home/user/work/scripts')
from etv_orig import fold_template, local_norm, time_fit, refine
C_AU_DAY = 173.1446

def load(tic, lcdir='/home/user/work/lc'):
    T, F, E, S, CR = [], [], [], [], {}
    for f in sorted(glob.glob(f'{lcdir}/{tic}_s*.fits')):
        with fits.open(f) as h:
            d = h[1].data; sec = int(f.split('_s')[-1][:3])
            m = (d['QUALITY'] == 0) & np.isfinite(d['PDCSAP_FLUX']) & np.isfinite(d['TIME'])
            if m.sum() < 500: continue
            fl = d['PDCSAP_FLUX'][m]; med = np.nanmedian(fl)
            T.append(d['TIME'][m]); F.append(fl / med); E.append(d['PDCSAP_FLUX_ERR'][m] / med); S.append(np.full(m.sum(), sec))
            CR[sec] = (h[1].header.get('CROWDSAP'), h[1].header.get('FLFRCSAP'))
    t, f, e, s = map(np.concatenate, (T, F, E, S)); o = np.argsort(t)
    return t[o], f[o], e[o], s[o], CR

def segments(t, f, e, P, tc0, half):
    n = np.unique(np.round((t - tc0) / P)); segs = []
    for k in n:
        tc = tc0 + k * P
        r = local_norm(t, f, tc, half)
        if r is None: continue
        w, fn = r
        inn = np.abs(t[w] - tc) < half
        dtc = np.median(np.diff(t[w])) if w.sum() > 3 else 2 / 1440
        if inn.sum() < 0.7 * (2 * half / dtc): continue
        if (np.sum((t[w] - tc) < -0.3 * half) < 3) or (np.sum((t[w] - tc) > 0.3 * half) < 3): continue
        segs.append((k, tc, t[w], fn[w], e[w]))
    return segs

def measure(t, f, e, P, tc0, half, tpl=None):
    segs = segments(t, f, e, P, tc0, half)
    if len(segs) < 6: return None
    if tpl is None:
        TT = np.concatenate([s[2] for s in segs]); FF = np.concatenate([s[3] for s in segs])
        tpl = fold_template(TT, FF, P, tc0, half)
    tx, ty = tpl; out = []
    for k, tc, tt, ff, ee in segs:
        w = np.abs(tt - tc) < 1.5 * half
        try: dt, sdt, a, sa, c2 = time_fit(tt[w], ff[w], ee[w], tx, ty, tc, half)
        except Exception: continue
        out.append((k, tc + dt, sdt, a, sa, c2))
    return np.array(out), tpl

def timing(t, f, e, s, P, tc0, half, tpl=None):
    """two passes (refine ephemeris, re-measure) exactly as the original search"""
    m = measure(t, f, e, P, tc0, half, tpl)
    if m is None: return None
    out, tp = m
    c, oc, good = refine(out, P, tc0)
    m = measure(t, f, e, c[1], c[0], half, tpl)
    if m is None: return None
    out, tp = m
    c, oc, good = refine(out, c[1], c[0])
    sec = np.array([s[np.argmin(np.abs(t - x))] for x in out[:, 1]])
    df = pd.DataFrame(dict(k=out[:, 0], T=out[:, 1], eT=out[:, 2], dep=out[:, 3], edep=out[:, 4], chi2r=out[:, 5], oc=oc, good=good, sec=sec))
    return df, c, tp

def binsec(df):
    d = df[df.good].copy(); d['ocm'] = d.oc * 1440; d['em'] = d.eT * 1440
    rows = []
    for sc, x in d.groupby('sec'):
        w = 1 / x.em ** 2; m = np.sum(w * x.ocm) / w.sum(); ef = 1 / np.sqrt(w.sum())
        es = x.ocm.std() / np.sqrt(len(x)) if len(x) > 1 else ef
        rows.append(dict(sec=sc, T=x['T'].mean(), oc=m, e=max(ef, es), dep=x.dep.median(), n=len(x)))
    return pd.DataFrame(rows)

def kepler(M, e):
    E = M.copy()
    for _ in range(20): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def ltte(T, P2, Tp, A, e, w):
    M = 2 * np.pi * (T - Tp) / P2
    E = kepler(np.mod(M, 2 * np.pi), e)
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return A * ((1 - e ** 2) / (1 + e * np.cos(v)) * np.sin(v + w) + e * np.sin(w))

def fit_ltte(T, y, e, Pmin=40, Pmax=None, nP=12):
    T0 = T.mean(); span = np.ptp(T); Pmax = Pmax or 3 * span; best = None
    for P2 in np.exp(np.linspace(np.log(Pmin), np.log(Pmax), nP)):
        for ee in (0.1, 0.5):
            for w in (1.0, 4.0):
                for tp in np.linspace(0, P2, 2, endpoint=False):
                    def r(p):
                        P2_, tp_, A, e_, w_, c0, c1 = p
                        return (y - (c0 + c1 * (T - T0) + ltte(T, P2_, T0 + tp_, A, e_, w_))) / e
                    try:
                        s = least_squares(r, [P2, tp, max(np.ptp(y) / 2, 0.1), ee, w, 0, 0],
                            bounds=([P2 * 0.7, -1e5, 0, 0, -10, -1e4, -10], [P2 * 1.4, 1e5, 1e4, 0.9, 10, 1e4, 10]), max_nfev=200)
                    except Exception: continue
                    if best is None or s.cost < best.cost: best = s
    X = np.vstack([np.ones_like(T), T - T0]).T
    cl, *_ = np.linalg.lstsq(X / e[:, None], y / e, rcond=None); chil = np.sum(((y - X @ cl) / e) ** 2)
    P2, tp, A, ee, w, c0, c1 = best.x
    return dict(P2=P2, A=A, e=ee, w=w, Tp=T0 + tp, c0=c0, c1=c1, T0=T0, chi2=2 * best.cost, chi2_lin=chil, n=len(y),
                dchi2=chil - 2 * best.cost)

def stats(dfs):
    """dfs: per-eclipse-type DataFrames -> sector-binned O-C and LTTE fit.
    With primary+secondary, the fitted series is their per-sector average (cancels apsidal motion to
    first order; LTTE moves both the same way) and 'half_diff' (p-s)/2 is kept as an apsidal tracer."""
    Bs = [binsec(d) for d in dfs]; Bs = [b[b.n >= 1].set_index('sec') for b in Bs]
    if len(Bs) == 2:
        j = Bs[0].join(Bs[1], lsuffix='_p', rsuffix='_s', how='inner')
        B = pd.DataFrame(dict(T=(j.T_p + j.T_s) / 2, oc=(j.oc_p + j.oc_s) / 2, e=0.5 * np.hypot(j.e_p, j.e_s),
                              half_diff=(j.oc_p - j.oc_s) / 2, dep=j.dep_p, dep_s=j.dep_s, n=j.n_p + j.n_s))
    else:
        B = Bs[0]
    B = B.reset_index()
    T, y, e = B['T'].values.astype(float), B.oc.values.astype(float).copy(), B.e.values.astype(float)
    f = fit_ltte(T, y, e)
    X = np.vstack([np.ones_like(T), T - T.mean()]).T
    cl, *_ = np.linalg.lstsq(X / e[:, None], y / e, rcond=None)
    r = y - X @ cl
    f.update(ptp_min=np.ptp(r), rms_min=np.std(r), med_err_min=np.median(e), nsec=len(B))
    if 'half_diff' in B:
        hd = B.half_diff.values; f.update(halfdiff_ptp=np.ptp(hd - np.polyval(np.polyfit(T, hd, 1), T)))
    return f, B

def inject(t, f, tpl, P, tc0, half, delay_fn=None, depth_scale=1.0):
    """multiply real flux by template eclipses centred at tc0+kP (+delay). template = normalised flux vs dt."""
    tx, ty = tpl; g = f.copy()
    ks = np.unique(np.round((t - tc0) / P))
    for k in ks:
        tc = tc0 + k * P
        if delay_fn is not None: tc = tc + delay_fn(tc) / 1440.
        w = np.abs(t - tc) < 2 * half
        if not w.any(): continue
        y = np.interp(t[w] - tc, tx, ty, left=1, right=1)
        y = 1 + (y - 1) * depth_scale
        g[w] = g[w] * y
    return g

def measure_rc(t, f, e, s, P, tc0, half, tpl=None, n_iter=3):
    """Re-centred timing (new in re-test): each eclipse's normalisation window and fit are centred on its own
    previous time estimate, and the template is rebuilt from eclipses aligned on their measured times.
    Needed when O-C is a sizeable fraction of the eclipse half-width (fixed windows then clip the eclipse)."""
    m = measure(t, f, e, P, tc0, half, tpl)
    if m is None: return None
    out, tp = m
    cen = {int(k): T for k, T in zip(out[:, 0], out[:, 1])}
    for it in range(n_iter):
        segs = []
        for k, tc in cen.items():
            r = local_norm(t, f, tc, half)
            if r is None: continue
            w, fn = r
            inn = np.abs(t[w] - tc) < half
            dtc = np.median(np.diff(t[w])) if w.sum() > 3 else 2 / 1440
            if inn.sum() < 0.7 * (2 * half / dtc): continue
            if (np.sum((t[w] - tc) < -0.3 * half) < 3) or (np.sum((t[w] - tc) > 0.3 * half) < 3): continue
            segs.append((k, tc, t[w], fn[w], e[w]))
        if tpl is None:
            xs = np.concatenate([sg[2] - sg[1] for sg in segs]); ys = np.concatenate([sg[3] for sg in segs])
            tp = fold_template(xs, ys, 1e9, 0.0, half)   # P huge -> plain binning in dt
        else:
            tp = tpl
        tx, ty = tp; new = {}; rows = []
        for k, tc, tt, ff, ee in segs:
            w = np.abs(tt - tc) < 1.5 * half
            try: dt, sdt, a, sa, c2 = time_fit(tt[w], ff[w], ee[w], tx, ty, tc, half)
            except Exception: continue
            if not np.isfinite(dt) or abs(dt) > half: continue
            new[k] = tc + dt; rows.append((k, tc + dt, sdt, a, sa, c2))
        cen = new
    out = np.array(sorted(rows))
    c, oc, good = refine(out, P, tc0)
    sec = np.array([s[np.argmin(np.abs(t - x))] for x in out[:, 1]])
    df = pd.DataFrame(dict(k=out[:, 0], T=out[:, 1], eT=out[:, 2], dep=out[:, 3], edep=out[:, 4], chi2r=out[:, 5], oc=oc, good=good, sec=sec))
    return df, c, tp
