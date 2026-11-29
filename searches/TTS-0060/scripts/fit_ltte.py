"""Light-travel-time (third-star orbit) fit to per-sector eclipse times.
Uses the average of deeper and shallower eclipse where both exist (a third star moves both the same way).
Prints the fit, the straight-line and parabola chi2 for comparison, and the minimum third-star mass."""
import sys, json, numpy as np, pandas as pd
from scipy.optimize import least_squares, brentq
C_AU_DAY = 173.1446

def kepler(M, e):
    E = M.copy()
    for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def ltte(T, P2, Tp, A, e, w):
    M = 2 * np.pi * (T - Tp) / P2
    E = kepler(np.mod(M, 2 * np.pi), e)
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return A * ((1 - e ** 2) / (1 + e * np.cos(v)) * np.sin(v + w) + e * np.sin(w))

def series(tic):
    z = np.load(f'/root/work2/etv/{tic}.npz')
    bp = pd.DataFrame(z['p_bin'], columns=['sec', 'T', 'oc', 'e', 'n']).set_index('sec')
    if 's_bin' in z:
        bs = pd.DataFrame(z['s_bin'], columns=['sec', 'T', 'oc', 'e', 'n']).set_index('sec')
        j = bp.join(bs, rsuffix='_s', how='left')
        both = j.oc_s.notna()
        oc = np.where(both, (j.oc + j.oc_s) / 2, j.oc); e = np.where(both, 0.5 * np.hypot(j.e, j.e_s), j.e)
        return j['T'].values, oc * 1440, e * 1440
    return bp['T'].values, bp.oc.values * 1440, bp.e.values * 1440

def series_raw(tic):
    """every eclipse time; secondary gets its own zero point (flag column)."""
    z = np.load(f'/root/work2/etv/{tic}.npz'); T, y, e, fl = [], [], [], []
    for i, lab in enumerate(('p', 's')):
        if lab not in z: continue
        a = z[lab]; g = a[:, 7].astype(bool)
        T.append(a[g, 1]); y.append(a[g, 6] * 1440); e.append(a[g, 2] * 1440); fl.append(np.full(g.sum(), i))
    T, y, e, fl = map(np.concatenate, (T, y, e, fl))
    # error scale: inflate so a smooth curve through each sector has chi2r ~1 (red noise inside sectors)
    return T, y, e, fl

def fit(T, y, e, Pgrid, fixP=None, efloor=0.0):
    e = np.hypot(e, efloor); T0 = T.mean(); best = None
    grid = [fixP] if fixP else Pgrid
    for P2 in grid:
        for ee in (0.05, 0.4):
            for w in (0.5, 2.5, 4.5):
                for tp in np.linspace(0, P2, 4, endpoint=False):
                    def r(p):
                        P2_, tp_, A, e_, w_, c0, c1 = p
                        if fixP: P2_ = fixP
                        return (y - (c0 + c1 * (T - T0) + ltte(T, P2_, T0 + tp_, A, e_, w_))) / e
                    lo = [P2 * (0.999 if fixP else 0.7), -1e5, 0, 0, -10, -1e3, -1]; hi = [P2 * (1.001 if fixP else 1.4), 1e5, 1e3, 0.9, 10, 1e3, 1]
                    try: s = least_squares(r, [P2, tp, max(np.ptp(y) / 2, 0.1), ee, w, 0, 0], bounds=(lo, hi), max_nfev=400)
                    except Exception: continue
                    if best is None or s.cost < best.cost: best = s
    return best

def run(tic, m12=2.0, fixP=None):
    T, y, e = series(tic); span = T.max() - T.min()
    X = np.vstack([np.ones_like(T), T - T.mean()]).T
    cl, *_ = np.linalg.lstsq(X / e[:, None], y / e, rcond=None); chil = float(np.sum(((y - X @ cl) / e) ** 2))
    X2 = np.column_stack([X, (T - T.mean()) ** 2]); cq, *_ = np.linalg.lstsq(X2 / e[:, None], y / e, rcond=None)
    chiq = float(np.sum(((y - X2 @ cq) / e) ** 2))
    s = fit(T, y, e, np.exp(np.linspace(np.log(100), np.log(3 * span), 24)), fixP)
    P2, tp, A, ee, w, c0, c1 = s.x
    if fixP: P2 = fixP
    chi = float(2 * s.cost); n = len(y)
    a12 = A / 1440 * C_AU_DAY; fm = a12 ** 3 / (P2 / 365.25) ** 2
    m3 = brentq(lambda m: m ** 3 / (m12 + m) ** 2 - fm, 1e-6, 100) if fm > 0 else 0
    out = dict(tic=int(tic), n=n, span=float(span), P2=float(P2), A_min=float(A), e=float(ee), w=float(w), chi2=chi, chi2_lin=chil, chi2_quad=chiq,
               dof=n - 7, a12sini_AU=float(a12), fm=float(fm), m3min_for_m12=float(m3), m12_assumed=m12,
               P2_covered=bool(P2 < span))
    return out

if __name__ == '__main__':
    tic = int(sys.argv[1]); fixP = float(sys.argv[2]) if len(sys.argv) > 2 else None
    print(json.dumps(run(tic, fixP=fixP), indent=1))

def run_raw(tic, m12=2.0, fixP=None, Pmin=100):
    """fit every eclipse time; secondary zero point free; errors scaled so the best fit has chi2r=1."""
    T, y, e, fl = series_raw(tic); span = T.max() - T.min(); T0 = T.mean()
    def model(p, P2):
        tp, A, e_, w_, c0, c1, ds = p
        return c0 + c1 * (T - T0) + ds * (fl == 1) + ltte(T, P2, T0 + tp, A, e_, w_)
    best = None
    grid = [fixP] if fixP else np.exp(np.linspace(np.log(Pmin), np.log(3 * span), 30))
    for P2 in grid:
        for ee in (0.1, 0.5):
            for w in (0.5, 2.5, 4.5):
                for tp in np.linspace(0, P2, 4, endpoint=False):
                    try:
                        s = least_squares(lambda p: (y - model(p, P2)) / e, [tp, max(np.ptp(y) / 2, .1), ee, w, 0, 0, 0],
                                          bounds=([-1e5, 0, 0, -10, -1e3, -1, -1e3], [1e5, 1e3, 0.95, 10, 1e3, 1, 1e3]), max_nfev=300)
                    except Exception: continue
                    if best is None or s.cost < best[1].cost: best = (P2, s)
    P2, s = best
    if not fixP:   # free period polish
        p0 = np.r_[s.x, P2]
        s2 = least_squares(lambda p: (y - model(p[:-1], p[-1])) / e, p0,
                           bounds=([-1e5, 0, 0, -10, -1e3, -1, -1e3, P2 * 0.8], [1e5, 1e3, 0.95, 10, 1e3, 1, 1e3, P2 * 1.25]), max_nfev=2000)
        P2 = s2.x[-1]; x = s2.x[:-1]; cost = s2.cost; J = s2.jac
    else:
        x = s.x; cost = s.cost; J = s.jac
    n = len(y); k = len(x) + (0 if fixP else 1)
    chi = 2 * cost; scale = np.sqrt(chi / (n - k))
    cov = np.linalg.pinv(J.T @ J) * scale ** 2; err = np.sqrt(np.diag(cov))
    Xl = np.column_stack([np.ones_like(T), T - T0, fl == 1]); cl, *_ = np.linalg.lstsq(Xl / e[:, None], y / e, rcond=None)
    chil = float(np.sum(((y - Xl @ cl) / e) ** 2))
    tp, A, ee, w, *_ = x
    a12 = A / 1440 * C_AU_DAY; fm = a12 ** 3 / (P2 / 365.25) ** 2
    m3 = brentq(lambda m: m ** 3 / (m12 + m) ** 2 - fm, 1e-6, 100) if fm > 0 else 0
    return dict(tic=int(tic), n=n, span=float(span), P2=float(P2), P2_err=float(err[-1]) if not fixP else 0.0, A_min=float(A), A_err=float(err[1]),
                e=float(ee), e_err=float(err[2]), chi2r_scaled_from=float(chi / (n - k)), dchi2_vs_line=float((chil - chi) / scale ** 2),
                a12sini_AU=float(a12), fm=float(fm), m3min=float(m3), m12_assumed=m12, P2_covered=bool(P2 < span), tp=float(T0 + tp), w=float(w))
