"""Which LEO-Vetter flag fired for TOI-4505.01, with the same inputs deep_periodic gives it (verbose)."""
import json, sys, io, contextlib
import numpy as np
from transit import data, periodic, star as _star
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds
TIC = 150299840
V = json.load(open(sys.argv[1]))['signals'][0]['vet']
L = data.load(TIC); st = data.star(TIC)
t, f, sd, _ = periodic.prep(L, star=st)
sm = _star.measure(st)
e = np.full_like(f, sd) if np.ndim(sd) == 0 else sd
R, Re, M, Me = sm['R'], sm['R_e'], sm['M'], sm['M_e']
T, lg = st.get('teff'), st.get('logg')
u1, u2 = quadratic_ldc(float(T), float(lg)); rho = M / R ** 3
star = dict(tic=TIC, rad=R, e_rad=Re, mass=M, e_mass=Me, Teff=float(T), e_Teff=150., logg=float(lg), e_logg=0.1, rho=rho,
            e_rho=rho * np.hypot(Me / M, 3 * Re / R), u1=float(u1), u2=float(u2))
o = np.argsort(t)
tl = TCELightCurve(TIC, t[o], f[o], f[o], e[o], V['P'], V['t0'], V['dur_h'] / 24)
tl.compute_flux_metrics(star, verbose=False)
print('FA', check_thresholds(tl.metrics, 'FA', verbose=True))
print('FP', check_thresholds(tl.metrics, 'FP', verbose=True))
keep = {k: (float(v) if np.ndim(v) == 0 else None) for k, v in tl.metrics.items() if np.ndim(v) == 0}
json.dump(dict(star=star, metrics=keep), open(sys.argv[2], 'w'), indent=1, default=float)
