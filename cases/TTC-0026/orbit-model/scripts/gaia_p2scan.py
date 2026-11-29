"""Step 6b (Beacon): which outer periods do the eclipse times and Gaia DR3's curved path each prefer?
For outer periods from 2,500 to 3,700 days: refit the timing model with the period held fixed (from the best fit's
other values), and find the best match to Gaia DR3's curvature numbers over tilts and sky turns (dark third star;
an ordinary one gives Beacon almost no light). Same DR3 simulation and 15% allowance as gaia.py.
Usage: gaia_p2scan.py beacon"""
import sys
sys.argv = sys.argv[:2] + ['1']
from common import *
import pandas as pd
from scipy.optimize import least_squares
import ltte as L
s = star(sys.argv[1]); K = 1
src = open(os.path.join(HERE, 'gaia.py')).read(); exec(src[src.index('rng = np.random'):src.index('# ---- draws')])
F = json.load(open(os.path.join(s['data'], 'fit_full.json'))); b = F['best']
D = pd.read_csv(os.path.join(s['data'], 'eclipse_times.csv'))
n = D['cycle'].values; sec = (D['kind'] == 'second').values.astype(float); T = D['T'].values; err = D['err'].values * L.DAY
jit = F['post']['jitter_min'][2]; ee = np.hypot(err, jit)
x0 = np.array([b[k] for k in L.NAMES[:8]])
rows = []
incs = np.radians(np.linspace(5, 90, 35)); Oms = np.linspace(0, np.pi, 24, endpoint=False)
for P2 in np.arange(2500, 3701, 50):
    def r(p):
        q = np.r_[p[:3], P2, p[3:], 0.0]
        if q[6] ** 2 + q[7] ** 2 >= 0.95: return np.full(len(T), 1e3)
        return L.resid_min(q, n, sec, T) / ee
    best = None
    for dtp in (-200, 0, 200):
        st = np.r_[x0[:3], x0[4] + dtp, x0[5:]]
        try: rr = least_squares(r, st, x_scale='jac', max_nfev=3000)
        except Exception: continue
        if best is None or rr.cost < best.cost: best = rr
    q = np.r_[best.x[:3], P2, best.x[3:], 0.0]; e_, w_ = L.ew(q)
    a12sini = q[5] / AU_MIN
    II, OO = np.meshgrid(incs, Oms); II = II.ravel(); OO = OO.ravel()
    ra, de = orbit_xy(tb[T_DR3][None, :], P2, q[4], e_, w_, (a12sini / np.sin(II))[:, None] * DR3['plx'], II[:, None], OO[:, None])
    wAL = ra * np.sin(psi[T_DR3])[None, :] + de * np.cos(psi[T_DR3])[None, :]
    c = wAL @ Pinv.T; acc = c[:, 5:7]; jerk = c[:, 7:9]
    A_ = np.hypot(*acc.T); J_ = np.hypot(*jerk.T); ang = np.degrees(np.arccos(np.clip(np.sum(acc * jerk, 1) / (A_ * J_), -1, 1)))
    c5 = wAL @ P5.T; t_hip = 2448349.0625 - 2457000
    rh = orbit_xy(np.array([[t_hip]]), P2, q[4], e_, w_, (a12sini / np.sin(II))[:, None] * DR3['plx'], II[:, None], OO[:, None])
    rg = orbit_xy(np.array([[T_REF]]), P2, q[4], e_, w_, (a12sini / np.sin(II))[:, None] * DR3['plx'], II[:, None], OO[:, None])
    dV = np.hypot(*(c5[:, 3:5] - np.c_[(rg[0] - rh[0])[:, 0], (rg[1] - rh[1])[:, 0]] / ((T_REF - t_hip) / 365.25)).T) * 4.74047 / DR3['plx']
    chi = ((A_ - OBS['acc']) / (0.15 * OBS['acc'])) ** 2 + ((J_ - OBS['jerk']) / (0.15 * OBS['jerk'])) ** 2 + ((ang - OBS['angle']) / 15) ** 2 \
        + ((dV - DR3['pma']['dVt']) / (0.15 * DR3['pma']['dVt'])) ** 2
    k = np.argmin(chi)
    rows.append(dict(P2=float(P2), timing_chi2=float(2 * best.cost), e=float(e_), tp=float(q[4]), a12sini_AU=float(a12sini),
                     alpha_sini_mas=float(a12sini * DR3['plx']), gaia_chi2_best=float(chi[k]), incl_deg=float(np.degrees(II[k])),
                     acc=float(A_[k]), jerk=float(J_[k]), angle=float(ang[k]), dVt=float(dV[k])))
    print(rows[-1])
R = pd.DataFrame(rows); R['timing_dchi2'] = R['timing_chi2'] - R['timing_chi2'].min()
R.to_csv(os.path.join(s['data'], 'gaia_dr3_period_scan.csv'), index=False, float_format='%.4g')
print(R.to_string())
