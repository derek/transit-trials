"""Shape of the TESS dip: a trapezoid (flat bottom, straight sides) fitted to the TESS-SPOC light curve within 0.6 d of the
dip, 10-minute exposures taken into account by averaging the model over each exposure. Errors: bootstrap of the residuals.
   python s14_dip_shape.py lc.npz TC out.json DEPTH_GUESS T14_GUESS_H   (TTS-0320 copy: window +-1.2 d, wider bounds)"""
import sys, json, numpy as np
from scipy.optimize import least_squares
d = np.load(sys.argv[1]); tc0 = float(sys.argv[2])
m = np.abs(d['t'] - tc0) < 1.2; t = d['t'][m] - tc0; f = d['f'][m]
texp = float(np.median(np.diff(t)))


def model(p, t):
    tc, depth, t14, tau, base = p                      # tau = ingress (= egress) time
    tt = (t[:, None] + np.linspace(-0.5, 0.5, 7)[None, :] * texp)
    x = np.abs(tt - tc); y = np.clip((t14 / 2 - x) / max(tau, 1e-4), 0, 1)
    return base - depth * y.mean(axis=1)


p0 = [0.0, float(sys.argv[4]), float(sys.argv[5]) / 24, 0.4 / 24, 1.0]
r = least_squares(lambda p: model(p, t) - f, p0, bounds=([-0.3, 0, 0.03, 0.002, 0.98], [0.3, 0.05, 0.7, 0.3, 1.02]))
res = f - model(r.x, t); rng = np.random.default_rng(1); B = []
for k in range(300):
    fb = model(r.x, t) + rng.choice(res, len(res))
    B.append(least_squares(lambda p: model(p, t) - fb, r.x, bounds=([-0.3, 0, 0.03, 0.002, 0.98], [0.3, 0.05, 0.7, 0.3, 1.02])).x)
B = np.array(B); sd = B.std(axis=0)
out = dict(tc_btjd=tc0 + r.x[0], tc_err_d=sd[0], depth=r.x[1], depth_err=sd[1], t14_h=r.x[2] * 24, t14_err_h=sd[2] * 24, ingress_h=r.x[3] * 24, ingress_err_h=sd[3] * 24,
           flat_bottom_h=(r.x[2] - 2 * r.x[3]) * 24, scatter=float(np.std(res)), n_points=int(m.sum()), exposure_min=texp * 1440)
out = {k: float(v) for k, v in out.items()}
json.dump(out, open(sys.argv[3], 'w'), indent=1); print(json.dumps(out, indent=1))
