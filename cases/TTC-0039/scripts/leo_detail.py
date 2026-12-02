"""LEO-Vetter on TOI-173.01 again, the same call as DIPLO 0.2.0's deep tests (transit.vetters.leo inputs), but with
LEO-Vetter's own verbose output, so the case can say which false-positive check raised the flag.

    python scripts/leo_detail.py diplo/results.json data/leo_detail.json
"""
import json, sys, io, contextlib
import numpy as np
from transit import data, periodic, star as _star
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds

TIC = 270341214
V = json.load(open(sys.argv[1]))['signals'][0]['vet']
L = data.load(TIC); st = data.star(TIC)
t, f, sd, _ = periodic.prep(L, star=st)
e = np.full(len(t), sd)
sm = _star.measure(st)
R, Re, M, Me = sm['R'], sm['R_e'], sm['M'], sm['M_e']
T, lg = st.get('teff'), st.get('logg')
u1, u2 = quadratic_ldc(float(T), float(lg))
rho = M / R ** 3
star = dict(tic=TIC, rad=R, e_rad=Re, mass=M, e_mass=Me, Teff=float(T), e_Teff=150., logg=float(lg), e_logg=0.1, rho=rho,
            e_rho=rho * np.hypot(Me / M, 3 * Re / R), u1=float(u1), u2=float(u2))
o = np.argsort(t)
tl = TCELightCurve(TIC, t[o], f[o], f[o], e[o], V['P'], V['t0'], V['dur_h'] / 24)
tl.compute_flux_metrics(star, verbose=False)
log = io.StringIO()
with contextlib.redirect_stdout(log):
    fa = check_thresholds(tl.metrics, 'FA', verbose=True)
    fp = check_thresholds(tl.metrics, 'FP', verbose=True)
print(log.getvalue())
met = {k: (float(v) if np.ndim(v) == 0 and isinstance(v, (int, float, np.floating, np.integer)) else None)
       for k, v in tl.metrics.items()}
json.dump(dict(FA=bool(fa), FP=bool(fp), messages=log.getvalue().splitlines(), star=star, metrics=met),
          open(sys.argv[2], 'w'), indent=1, default=str)
