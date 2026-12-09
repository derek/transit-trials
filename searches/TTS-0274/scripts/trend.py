"""Per-year transit duration/depth trends for bright known giants (TTS-0274, Q-0019). Measures only; no DIPLO gate touched."""
import sys, json, warnings
sys.path.insert(0, 'tools')
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
import hunt_kit as hk
warnings.filterwarnings('ignore')
RNG = np.random.default_rng(274)

def trap(t, t0, P, d, T, tau):
    """Trapezoid dip: depth d, total duration T, ingress time tau (days)."""
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    a = np.abs(ph)
    tau = max(tau, 1e-4)
    m = np.clip((0.5 * T - a) / tau, 0, 1)
    return 1 - d * m

def detrend(t, f, s, t0, P, T):
    out = np.full_like(f, np.nan)
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    for sec in np.unique(s):
        i = np.where(s == sec)[0]
        ff = f[i].copy(); intr = np.abs(ph[i]) < 0.8 * T
        ff[intr] = np.nan
        w = int(max(0.75, 3 * T) / (2 / 1440))  # ~0.75 d or 3 durations, 2-min cadence
        w = max(w | 1, 51)
        good = np.isfinite(ff)
        if good.sum() < 200: continue
        # running median on the masked series, interpolated through the gaps
        base = np.interp(t[i], t[i][good], median_filter(ff[good], size=min(w, good.sum() // 2 * 2 - 1), mode='nearest'))
        out[i] = f[i] / base
    return out

def prep(L):
    q = L['q'] == 0
    t, f, s = L['t'][q], L['f'][q], L['s'][q]
    ok = np.isfinite(t) & np.isfinite(f)
    t, f, s = t[ok], f[ok], s[ok]
    return t, f / np.nanmedian(f), s

def year_of(t):
    return np.floor((t - t.min()) / 365.25 + 0.0).astype(int)

def analyse(t, f, s, P, t0, T, d):
    """Global fit, then per-year (depth, T14, mid-time offset) with shape ratio fixed. Returns dict or None."""
    fd = detrend(t, f, s, t0, P, T)
    ok = np.isfinite(fd)
    t, fd, s = t[ok], fd[ok], s[ok]
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    near = np.abs(ph) < 2.5 * T                                   # keep only windows around transit
    t, fd = t[near], fd[near]
    if len(t) < 300: return None
    sig = 1.4826 * np.median(np.abs(fd - np.median(fd)))
    def g(p): return (fd - trap(t, p[0], P + p[1], p[2], p[3], p[4])) / sig
    r = least_squares(g, [t0, 0, d, T, 0.15 * T], x_scale=[0.003, 1e-5, 0.1 * d, 0.1 * T, 0.05 * T],
                      bounds=([t0 - 0.2, -2e-3, 0, 0.3 * T, 1e-3], [t0 + 0.2, 2e-3, 3 * d, 2.5 * T, 0.5 * T]))
    t0g, dP, dg, Tg, taug = r.x
    Pg = P + dP
    ratio = taug / Tg
    yr = year_of(t)
    rows = []
    for y in np.unique(yr):
        m = yr == y
        epochs = np.unique(np.round((t[m] - t0g) / Pg))
        # epochs with in-transit coverage
        cover = [e for e in epochs if np.sum(np.abs(t[m] - (t0g + e * Pg)) < 0.5 * Tg) > 0.5 * Tg / (2 / 1440)]
        if len(cover) < 3: continue
        tm, fm = t[m], fd[m]
        def gy(p): return (fm - trap(tm, t0g + p[2], Pg, p[0], p[1], ratio * p[1])) / sig
        ry = least_squares(gy, [dg, Tg, 0], x_scale=[0.1 * dg, 0.1 * Tg, 0.003],
                           bounds=([0, 0.3 * Tg, -0.1], [3 * dg, 2.5 * Tg, 0.1]))
        J = ry.jac; cov = np.linalg.pinv(J.T @ J) * max(1.0, np.sum(ry.fun ** 2) / max(1, len(fm) - 3))
        e = np.sqrt(np.diag(cov))
        rows.append((float(np.mean(tm)), ry.x[0], e[0], ry.x[1], e[1], ry.x[2], e[2], len(cover)))
    if len(rows) < 3: return dict(n_years=len(rows), ok=False, depth=dg, T=Tg)
    R = np.array(rows); x = (R[:, 0] - R[:, 0].mean()) / 365.25
    out = dict(ok=True, n_years=len(R), depth=dg, T=Tg, ratio=ratio, base=float(np.ptp(R[:, 0]) / 365.25),
               dep_per_year=R[:, 1].tolist(), T_per_year=R[:, 3].tolist(), n_tr=R[:, 7].tolist())
    for name, col in (('T', 3), ('depth', 1)):
        y, e = R[:, col], R[:, col + 1]
        w = 1 / e ** 2
        A = np.vstack([np.ones_like(x), x]).T
        cov = np.linalg.inv(A.T @ (A * w[:, None])); b = cov @ (A.T @ (w * y))
        chi2 = np.sum(w * (y - A @ b) ** 2); dof = len(R) - 2
        scale = max(1.0, np.sqrt(chi2 / dof)) if dof > 0 else 1.0    # inflate when scatter exceeds errors
        out[name + '_slope_per_yr'] = float(b[1]); out[name + '_slope_err'] = float(np.sqrt(cov[1, 1]) * scale)
        out[name + '_sigma'] = float(b[1] / (np.sqrt(cov[1, 1]) * scale))
        out[name + '_frac_per_yr'] = float(b[1] / b[0])
    return out

def inject(t, f, s, P, t0, T, d, drift=0.0, shift=0.37):
    """Control/planted: remove data near the real transit, add a trapezoid at a shifted phase (duration grows `drift`/yr)."""
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    keep = np.abs(ph) > 1.2 * T
    t, f, s = t[keep], f[keep], s[keep]
    t0n = t0 + shift * P
    Tt = T * (1 + drift * (t - t.mean()) / 365.25)
    tau = 0.15 * Tt
    phn = (t - t0n + 0.5 * P) % P - 0.5 * P
    m = np.clip((0.5 * Tt - np.abs(phn)) / tau, 0, 1)
    return t, f * (1 - d * m), s, t0n

if __name__ == '__main__':
    smp = pd.read_csv('searches/TTS-0274/data/sample.csv')
    res = []
    for _, r in smp.iterrows():
        tic = int(r['TIC ID']); P = r['Period (days)']; t0 = r['Epoch (BJD)'] - 2457000; T = r['Duration (hours)'] / 24; d = r['Depth (ppm)'] * 1e-6
        rec = dict(tic=tic, toi=r['TOI'], tmag=r['TESS Mag'], P=P)
        try:
            L, src = hk.load(tic); t, f, s = prep(L)
        except Exception as ex:
            rec.update(status='unmeasured', why=f'no light curve: {ex}'); res.append(rec); print(rec, flush=True); continue
        rec['src'] = src; rec['n_sectors'] = int(len(np.unique(s)))
        try:
            a = analyse(t, f, s, P, t0, T, d)
        except Exception as ex:
            a = None; rec['why'] = f'fit failed: {ex}'
        if a is None or not a['ok']:
            rec.update(status='unmeasured', why=rec.get('why', 'fewer than 3 years with 3+ covered transits'), fit=a)
        else:
            rec.update(status='measured', real=a)
            dd, TT = a['depth'], a['T']
            for kind, drift in (('null', 0.0), ('planted', 0.10)):
                out = []
                for sh in (0.31, 0.5, 0.69):
                    try:
                        ti, fi, si, t0n = inject(t, f, s, P, t0, TT, dd, drift, sh)
                        o = analyse(ti, fi, si, P, t0n, TT, dd)
                        if o and o['ok']: out.append(dict(T_sigma=o['T_sigma'], depth_sigma=o['depth_sigma'], T_frac=o['T_frac_per_yr']))
                    except Exception: pass
                rec[kind] = out
        res.append(rec); print({k: v for k, v in rec.items() if k not in ('real', 'null', 'planted')}, flush=True)
        json.dump(res, open('searches/TTS-0274/data/results.json', 'w'), default=float)
    json.dump(res, open('searches/TTS-0274/data/results.json', 'w'), default=float)
