"""Shared helpers for the Jitter (TIC 167208380) orbit fit."""
import os
import sys, pickle, numpy as np
sys.path.insert(0, os.environ.get('LCCACHE_DIR', '/mnt/project-files/shared-data'))   # or the repo's tools/ folder
import batman
WORK = os.environ.get('JIT_WORK', 'work')
P0 = 18.3197; T00 = 2065.4663 - 40 * 18.3197     # starting linear ephemeris (BTJD), retest csv
U = (0.24, 0.30)                                  # quadratic limb darkening, F5 star in TESS band

def load(src):
    o = pickle.load(open(WORK + '/lc_all.pkl', 'rb'))
    d = o[src]
    q = np.asarray(d['quality']); t = np.asarray(d['time'], float); s = np.asarray(d['sector'])
    if src == 'qlp':
        f = np.asarray(d['sap_flux'], float); e = np.full_like(f, np.nan)
    else:
        f = np.asarray(d['pdcsap_flux'], float); e = np.asarray(d['pdcsap_flux_err'], float)
    m = (q == 0) & np.isfinite(f) & np.isfinite(t)
    t, f, e, s = t[m], f[m], e[m], s[m]
    for sec in np.unique(s):          # normalise per sector
        w = s == sec; med = np.nanmedian(f[w]); f[w] = f[w] / med; e[w] = e[w] / med
    if src == 'qlp':                  # QLP gives no per-point error: use the sector's robust scatter
        for sec in np.unique(s):
            w = s == sec; e[w] = 1.4826 * np.nanmedian(np.abs(np.diff(f[w]))) / np.sqrt(2)
    return t, f, e, s

def tmodel(t, tc, k, ars, b, exp=None):
    p = batman.TransitParams()
    p.t0 = tc; p.per = P0; p.rp = k; p.a = ars
    inc = np.degrees(np.arccos(np.clip(b / ars, -1, 1)))
    p.inc = inc; p.ecc = 0.; p.w = 90.; p.u = list(U); p.limb_dark = 'quadratic'
    if exp and exp > 0.003:
        m = batman.TransitModel(p, t, supersample_factor=7, exp_time=exp)
    else:
        m = batman.TransitModel(p, t)
    return m.light_curve(p)
