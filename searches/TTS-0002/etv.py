"""Measure eclipse times for one EB from all SPOC 2-min sectors and build O-C diagrams.
Usage inside python: run(tic) -> dict; saves npz of eclipse times to etv/<tic>.npz
"""
import numpy as np, glob, os, warnings
from astropy.io import fits
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
import pandas as pd
warnings.filterwarnings('ignore')
CAT = pd.read_csv('/home/user/work/cvz_targets.csv').set_index('tess_id')

def load(tic):
    T = []; F = []; E = []; S = []
    for f in sorted(glob.glob(f'/home/user/work/lc/{tic}_s*.fits')):
        try:
            with fits.open(f) as h:
                d = h[1].data
                m = (d['QUALITY'] == 0) & np.isfinite(d['PDCSAP_FLUX']) & np.isfinite(d['TIME'])
                if m.sum() < 500: continue
                fl = d['PDCSAP_FLUX'][m]; med = np.nanmedian(fl)
                T.append(d['TIME'][m]); F.append(fl / med); E.append(d['PDCSAP_FLUX_ERR'][m] / med)
                S.append(np.full(m.sum(), int(f.split('_s')[-1][:3])))
        except Exception:
            pass
    if not T: return None
    t, f, e, s = map(np.concatenate, (T, F, E, S))
    o = np.argsort(t)
    return t[o], f[o], e[o], s[o]

def eclipse_window(P, width_phase):
    return max(width_phase * P, 0.03)  # full width in days

def fold_template(t, f, P, tc, half, nb=80):
    ph = ((t - tc) / P + 0.5) % 1 - 0.5
    x = ph * P
    w = np.abs(x) < 1.6 * half
    bins = np.linspace(-1.6 * half, 1.6 * half, nb + 1)
    k = np.digitize(x[w], bins) - 1
    y = np.array([np.median(f[w][k == i]) if np.sum(k == i) > 5 else np.nan for i in range(nb)])
    xc = 0.5 * (bins[1:] + bins[:-1])
    g = np.isfinite(y)
    return xc[g], y[g]

def local_norm(t, f, tc, half):
    """divide by linear fit to out-of-eclipse flanks"""
    w = (np.abs(t - tc) < 3 * half)
    oot = w & (np.abs(t - tc) > 1.2 * half)
    if oot.sum() < 20: return None
    p = np.polyfit(t[oot] - tc, f[oot], 1)
    return w, f / np.polyval(p, t - tc)

def time_fit(tt, ff, ee, tx, ty, tc0, half):
    """fit shift dt and depth scale a of template to one eclipse"""
    def model(p):
        dt, a = p
        y = np.interp(tt - tc0 - dt, tx, ty, left=1.0, right=1.0)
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
    J = s.jac; cov = np.linalg.pinv(J.T @ J)
    chi2r = 2 * s.cost / max(len(ff) - 2, 1)
    err = np.sqrt(np.diag(cov)) * np.sqrt(max(chi2r, 1))
    return s.x[0], err[0], s.x[1], err[1], chi2r

def measure(t, f, e, P, t0, half, phase_off=0.0, ref=None):
    tc0 = t0 + phase_off * P
    # detrend lightly with eclipses masked: use local normalisation per eclipse instead
    # build template from locally normalised data
    n = np.round((t - tc0) / P)
    out = []
    # first pass: collect normalised data around each eclipse for template
    segs = []
    for k in np.unique(n):
        tc = tc0 + k * P
        r = local_norm(t, f, tc, half)
        if r is None: continue
        w, fn = r
        inn = np.abs(t[w] - tc) < half
        dtc = np.median(np.diff(t[w])) if w.sum() > 3 else 2 / 1440
        if inn.sum() < 0.7 * (2 * half / dtc): continue  # need >=70% coverage
        # coverage on both sides of centre
        if (np.sum((t[w] - tc) < -0.3 * half) < 3) or (np.sum((t[w] - tc) > 0.3 * half) < 3): continue
        segs.append((k, tc, t[w], fn[w], e[w]))
    if len(segs) < 6: return None
    TT = np.concatenate([s[2] for s in segs]); FF = np.concatenate([s[3] for s in segs])
    tx, ty = fold_template(TT, FF, P, tc0, half)
    if ref is not None: tx, ty = ref
    for k, tc, tt, ff, ee in segs:
        w = np.abs(tt - tc) < 1.5 * half
        try:
            dt, sdt, a, sa, c2 = time_fit(tt[w], ff[w], ee[w], tx, ty, tc, half)
        except Exception:
            continue
        out.append((k, tc + dt, sdt, a, sa, c2))
    return np.array(out), (tx, ty)

def refine(out, P, tc0):
    k, T, s = out[:, 0], out[:, 1], out[:, 2]
    w = 1 / s ** 2
    A = np.vstack([np.ones_like(k), k]).T
    for _ in range(3):
        c, *_ = np.linalg.lstsq(A * np.sqrt(w)[:, None], T * np.sqrt(w), rcond=None)
        res = T - A @ c
        mad = 1.4826 * np.median(np.abs(res - np.median(res)))
        good = np.abs(res) < 5 * max(mad, 1e-6) + 3 * s
        w = np.where(good, 1 / s ** 2, 0)
    return c, res, good

def run(tic, save=True):
    r = CAT.loc[tic]
    if isinstance(r, pd.DataFrame): r = r.iloc[0]
    d = load(tic)
    if d is None: return None
    t, f, e, s = d
    P = r.period; t0 = r.bjd0
    wp = r.prim_width_pf if np.isfinite(r.prim_width_pf) else r.prim_width_2g
    if not np.isfinite(wp): wp = 0.05
    half = max(0.5 * wp * P * 1.1, 0.02)
    half = min(half, 0.12 * P)
    res = {'tic': tic, 'P': P, 'nsec': len(np.unique(s)), 'span': t.max() - t.min()}
    store = {}
    # primary
    for lab, off in (('p', 0.0), ('s', None)):
        if lab == 's':
            sp = r.sec_pos_pf if np.isfinite(r.sec_pos_pf) else r.sec_pos_2g
            pp = r.prim_pos_pf if np.isfinite(r.prim_pos_pf) else r.prim_pos_2g
            if not (np.isfinite(sp) and np.isfinite(pp)): continue
            off = (sp - pp) % 1
            ws = r.sec_width_pf if np.isfinite(r.sec_width_pf) else r.sec_width_2g
            h2 = max(0.5 * ws * P * 1.1, 0.02) if np.isfinite(ws) else half
            h2 = min(h2, 0.12 * P)
        else:
            h2 = half
        m = measure(t, f, e, P, t0, h2, off)
        if m is None: continue
        out, tpl = m
        if len(out) < 6: continue
        # iterate: refine ephemeris then re-measure once
        c, oc, good = refine(out, P, t0 + off * P)
        P2 = c[1]; t02 = c[0] - off * P2
        m = measure(t, f, e, P2, t02, h2, off)
        if m is None: continue
        out, tpl = m
        c, oc, good = refine(out, P2, t02 + off * P2)
        store[lab] = np.column_stack([out, oc, good])
        res[lab + '_n'] = int(good.sum()); res[lab + '_P'] = c[1]; res[lab + '_T0'] = c[0]
        res[lab + '_rms_min'] = np.std(oc[good]) * 1440
        res[lab + '_mederr_min'] = np.median(out[good, 2]) * 1440
        sig = out[:, 2]
        res[lab + '_chi2r_lin'] = np.sum((oc[good] / sig[good]) ** 2) / max(good.sum() - 2, 1)
        # quadratic
        k = out[good, 0]; Tm = out[good, 1]
        cq = np.polyfit(k, Tm, 2, w=1 / sig[good])
        rq = Tm - np.polyval(cq, k)
        res[lab + '_chi2r_quad'] = np.sum((rq / sig[good]) ** 2) / max(good.sum() - 3, 1)
        res[lab + '_quad'] = cq[0]
        # binned per-sector O-C amplitude
        sec_of = np.array([s[np.argmin(np.abs(t - x))] for x in out[:, 1]])
        store[lab + '_sec'] = sec_of
        bins = pd.DataFrame({'sec': sec_of[good], 'oc': oc[good], 'w': 1 / sig[good] ** 2})
        g = bins.groupby('sec').apply(lambda x: pd.Series({'m': np.average(x.oc, weights=x.w), 'e': 1 / np.sqrt(x.w.sum())}))
        res[lab + '_secptp_min'] = (g.m.max() - g.m.min()) * 1440
        res[lab + '_sec_chi2r'] = np.sum((g.m / g.e) ** 2) / max(len(g) - 2, 1)
        store[lab + '_tpl'] = np.vstack(tpl)
    if save and store:
        os.makedirs('/home/user/work/etv', exist_ok=True)
        np.savez(f'/home/user/work/etv/{tic}.npz', **store)
    return res

if __name__ == '__main__':
    import sys
    print(run(int(sys.argv[1])))
