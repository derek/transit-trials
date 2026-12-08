"""TTS-0257 s06: (a) how often would a K = 5.8 km/s, 16.52 d orbit (Gaia's SB1 claim for star B) pass our RV shuffle test?
(b) cross-check on star A (strong in both kinds of data): its RV Keplerian fit vs its astrometric orbit (period fixed 15.7047 d).
An RV curve predicted from the astrometric elements for star B was NOT used: the omega convention of the Thiele-Innes constants could not be
calibrated on A (RV omega 99 deg vs astrometric 4 deg) and A is prograde while B is retrograde; B's predicted K (3-5 km/s) is also below
the per-visit RV error (3.7 km/s). Usage: python3 s06_rv_vs_astrometry.py"""
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mo, s05_second_signal as s5
from astropy.timeseries import LombScargle
PLX = {'A': 6.9947, 'B': 7.0041}
def rv_shape(t, P, e, tp, omega_deg, tr):
    M = 2*np.pi*(t - tr - tp)/P; E = mo.G.kepler_E(M, e)
    nu = 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2)); w = np.radians(omega_deg)
    return np.cos(nu + w) + e*np.cos(w)
def kpred(a0, inc, P, e, plx):
    return 4.740470 * 2*np.pi * (a0/plx) * np.sin(np.radians(inc)) / ((P/365.25) * np.sqrt(1 - e*e))
def test(name, mode, P, rvname):
    d = s5.load(name, mode); tr = float(np.mean(d['t'])); chi, e, tp, b = mo.fit_fixedP(d, P, tr)
    a0, inc, Om, om = mo.elements(*b[5:9]); K = kpred(a0, inc, P, e, PLX[name])
    t, v, er = np.load(f'data/rv_{rvname}.npy'); out = dict(P=P, e=e, a0=a0, incl=inc, omega=om, K_pred=K, chi2_astrometry=chi, n_rv=len(t))
    for lab, w in (('omega', om), ('omega+180', (om+180) % 360)):
        sh = rv_shape(t, P, e, tp, w, tr); X = np.vstack([np.ones_like(t), K*sh]).T; W = 1/er
        beta, *_ = np.linalg.lstsq(X*W[:, None], v*W, rcond=None); r = (v - X@beta)*W; cov = np.linalg.inv((X*W[:, None]).T @ (X*W[:, None]))
        out[lab] = dict(scale=float(beta[1]), scale_err=float(np.sqrt(cov[1, 1])), chi2=float(r@r), chi2_flat=float(np.sum(((v-np.average(v, weights=W**2))*W)**2)))
    return out
from scipy.optimize import least_squares
if __name__ == '__main__':
    res = {}
    t, v, er = np.load('data/rv_A.npy'); d = s5.load('A', 'ccd'); tr = float(np.mean(d['t'])); P = 15.7047
    chi, e, tp, b = mo.fit_fixedP(d, P, tr); a0, inc, Om, om = mo.elements(*b[5:9])
    def resid(x):
        K, e_, w, tpp, g = x; return (g + K*rv_shape(t, P, min(max(e_, 0), .95), tpp, w, tr) - v)/er
    best = None
    for w0 in range(0, 360, 45):
        for t0 in np.linspace(0, P, 8, endpoint=False):
            r = least_squares(resid, [25, 0.25, w0, t0, -19])
            if best is None or r.cost < best.cost: best = r
    K, e_, w, tpp, g = best.x
    res['A_cross_check'] = dict(astro=dict(e=e, tp_days=tp % P, a0_mas=a0, incl=inc, K_from_astrometry_kms=kpred(a0, inc, P, e, PLX['A'])),
                                rv=dict(K=abs(K), e=e_, tp_days=tpp % P, omega=(w + (180 if K < 0 else 0)) % 360, chi2=2*best.cost, n=len(t)), gaia_nss_K=28.96)
    print(res['A_cross_check'])
    # injection: K=5.8 km/s, P=16.52 d, e=0.54 into B's RV times/errors, noise from the errors; success = LS peak (3-200 d) beats shuffle p95 (0.452 from s02)
    t, v, er = np.load('data/rv_B.npy'); rng = np.random.default_rng(11); f = np.linspace(1/200., 1/3., 8000); hit = 0; n = 200; hit_at = 0
    for k in range(n):
        tp = rng.uniform(0, 16.52); om = rng.uniform(0, 360); sig = rv_shape(t, 16.52, 0.535, tp, om, 0.0)
        y = 5.8*sig + rng.normal(0, er); p = LombScargle(t, y, er).power(f); hit += p.max() > 0.452; hit_at += abs(1/f[np.argmax(p)] - 16.52) < 0.3
    res['inject_K5.8_16.52d'] = dict(n=n, peak_beats_shuffle_p95=hit/n, peak_at_right_period=hit_at/n)
    print(res['inject_K5.8_16.52d']); json.dump(res, open('data/rv_vs_astrometry.json', 'w'), indent=1)
