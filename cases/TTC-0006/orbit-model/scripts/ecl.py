"""Eclipse of one limb-darkened disc by another (opaque) disc.
Annuli fully behind the front disc are integrated in closed form; partly covered annuli by Gauss-Legendre
quadrature in an angle variable that removes the square-root end-point behaviour (smooth in all inputs)."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import numpy as np
_N = 40
_x, _w = np.polynomial.legendre.leggauss(_N)
_th = 0.5 * np.pi * (_x + 1); _wt = 0.5 * np.pi * _w
_cos, _sin = np.cos(_th), np.sin(_th)

def _disc(x, u1, u2):
    """integral of I over the back disc out to r0 (x=(r0/rb)^2), in units of pi*rb^2"""
    mu = np.sqrt(np.clip(1 - x, 0, 1))
    return x * (1 - u1 - u2) + (u1 + 2 * u2) * (2 / 3) * (1 - mu ** 3) - u2 * (x - x * x / 2)

def blocked_fraction(d, rf, rb, u1=0.30, u2=0.27):
    """Fraction of the back star's flux hidden. d: centre separation (array); rf, rb: front/back radii."""
    d = np.atleast_1d(np.abs(np.asarray(d, float))); out = np.zeros_like(d)
    m = d < rf + rb
    if not m.any(): return out
    dd = d[m]; tot = 1 - u1 / 3 - u2 / 6
    rfull = np.clip(rf - dd, 0, rb)
    res = _disc((rfull / rb) ** 2, u1, u2)
    rlo = np.minimum(np.abs(dd - rf), rb); rhi = np.minimum(rb, dd + rf)
    p = rhi > rlo + 1e-14
    if p.any():
        mid = 0.5 * (rlo[p] + rhi[p])[:, None]; half = 0.5 * (rhi[p] - rlo[p])[:, None]
        r = mid - half * _cos[None, :]
        mu = np.sqrt(np.clip(1 - (r / rb) ** 2, 0, 1))
        I = 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2
        c = (dd[p][:, None] ** 2 + r ** 2 - rf ** 2) / (2 * dd[p][:, None] * r)
        ang = np.arccos(np.clip(c, -1, 1))
        res[p] += (2 * r * ang * I * half * _sin[None, :] * _wt[None, :]).sum(1) / (np.pi * rb * rb)
    out[m] = res / tot
    return out
