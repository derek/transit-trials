"""Geometry, propagation and orbit fits for distant Solar System objects (hunt Q-0128).

Units: au, days, radians. Frame: ICRS axes, origin at the Solar System barycentre.
Short arcs (one season) use two-body motion about the barycentre with the Sun's and planets'
mass combined, the usual approximation beyond Neptune. Multi-year arcs use `fit_nbody`, which
integrates under the Sun and the four giant planets (positions from astropy's built-in ephemeris).
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import least_squares
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric_posvel, get_body_barycentric, solar_system_ephemeris
import astropy.units as u

K2 = 0.01720209895 ** 2               # GM_sun, au^3/day^2
MU_BARY = K2 * 1.0013418              # Sun + all planets
C_AU_DAY = 173.1446326847
ARCSEC = np.pi / 648000.0
EPS = np.radians(23.4392911)          # obliquity, J2000
CTIO = EarthLocation.from_geodetic(-70.80653 * u.deg, -30.16966 * u.deg, 2207 * u.m)   # MPC code W84
GM_PLANET = {"jupiter": K2 / 1047.3486, "saturn": K2 / 3497.898, "uranus": K2 / 22902.98, "neptune": K2 / 19412.24}
GM_SUN_INNER = K2 * (1 + 1 / 6023600 + 1 / 408523.71 + 1 / 328900.56 + 1 / 3098708)


def tdb_days(mjd_utc) -> np.ndarray:
    """UTC MJD -> TDB MJD (days)."""
    return Time(np.atleast_1d(mjd_utc), format="mjd", scale="utc").tdb.mjd


def observer(mjd_utc, site: EarthLocation = CTIO) -> np.ndarray:
    """Barycentric position (au) of the telescope at each UTC MJD."""
    t = Time(np.atleast_1d(mjd_utc), format="mjd", scale="utc")
    with solar_system_ephemeris.set("builtin"):
        earth, _ = get_body_barycentric_posvel("earth", t)
    topo, _ = site.get_gcrs_posvel(t)
    return (earth.xyz.to(u.au).value + topo.xyz.to(u.au).value).T


def unit(ra_deg, dec_deg) -> np.ndarray:
    ra, dec = np.radians(ra_deg), np.radians(dec_deg)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def radec(vec) -> tuple[np.ndarray, np.ndarray]:
    v = vec / np.linalg.norm(vec, axis=-1, keepdims=True)
    return np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360.0, np.degrees(np.arcsin(v[..., 2]))


def _stumpff(z):
    c = np.empty_like(z); s = np.empty_like(z)
    pos, neg, zero = z > 1e-8, z < -1e-8, np.abs(z) <= 1e-8
    sq = np.sqrt(z[pos]); c[pos] = (1 - np.cos(sq)) / z[pos]; s[pos] = (sq - np.sin(sq)) / sq ** 3
    sq = np.sqrt(-z[neg]); c[neg] = (np.cosh(sq) - 1) / (-z[neg]); s[neg] = (np.sinh(sq) - sq) / sq ** 3
    c[zero] = 0.5 - z[zero] / 24; s[zero] = 1 / 6 - z[zero] / 120
    return c, s


def kepler(state, dt, mu: float = MU_BARY) -> np.ndarray:
    """Two-body positions (n,3) at times dt (n,) after `state` (x,y,z,vx,vy,vz). Universal variables."""
    r0v, v0v = np.asarray(state[:3], float), np.asarray(state[3:], float)
    dt = np.atleast_1d(np.asarray(dt, float))
    r0 = np.linalg.norm(r0v); vr0 = r0v @ v0v / r0
    alpha = 2 / r0 - (v0v @ v0v) / mu
    sm = np.sqrt(mu)
    chi = sm * np.abs(alpha) * dt if alpha > 0 else sm * dt / r0
    for _ in range(50):
        z = alpha * chi ** 2
        c, s = _stumpff(z)
        f = r0 * vr0 / sm * chi ** 2 * c + (1 - alpha * r0) * chi ** 3 * s + r0 * chi - sm * dt
        fp = r0 * vr0 / sm * chi * (1 - z * s) + (1 - alpha * r0) * chi ** 2 * c + r0
        step = f / fp
        chi = chi - step
        if np.max(np.abs(step)) < 1e-10:
            break
    z = alpha * chi ** 2
    c, s = _stumpff(z)
    fl = 1 - chi ** 2 / r0 * c
    g = dt - chi ** 3 * s / sm
    return fl[:, None] * r0v + g[:, None] * v0v


def predict(state, t0, t_obs, obs, mu: float = MU_BARY) -> np.ndarray:
    """Unit vectors (n,3) from observer to object, with light-time, for a two-body orbit."""
    dt = np.asarray(t_obs) - t0
    pos = kepler(state, dt, mu)
    for _ in range(2):
        lt = np.linalg.norm(pos - obs, axis=1) / C_AU_DAY
        pos = kepler(state, dt - lt, mu)
    d = pos - obs
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def resid_arcsec(pred_u, obs_u) -> np.ndarray:
    """(n,2) residuals observed - predicted: east (RA*cos Dec) and north, arcsec."""
    ra_p, dec_p = radec(pred_u); ra_o, dec_o = radec(obs_u)
    dra = ((ra_o - ra_p + 180) % 360 - 180) * np.cos(np.radians(dec_o))
    return np.stack([dra, dec_o - dec_p], axis=1) * 3600.0


def fit_kepler(state0, t0, t_obs, obs, obs_u, mu: float = MU_BARY, bound: bool = True, max_nfev: int = 60):
    """Six-parameter two-body least-squares fit. Returns (state, rms_arcsec, residuals (n,2)).
    With bound=True a steep penalty keeps the speed under 99% of the escape speed, so short arcs
    cannot slide to an unbound orbit (the penalty is not part of the returned residuals)."""
    scale = np.array([1, 1, 1, 1e-3, 1e-3, 1e-3])

    def fun_plain(p):
        return resid_arcsec(predict(p * scale, t0, t_obs, obs, mu), obs_u).ravel()

    def fun(p):
        r = fun_plain(p)
        if not bound:
            return r
        st = p * scale
        over = (st[3:] @ st[3:]) / (2 * mu / np.linalg.norm(st[:3])) / 0.98 - 1.0
        return np.concatenate([r, [1e4 * max(0.0, over)]])

    sol = least_squares(fun, np.asarray(state0) / scale, method="lm", xtol=1e-10, ftol=1e-10, max_nfev=max_nfev)
    st = sol.x * scale
    res = fun_plain(sol.x).reshape(-1, 2)
    return st, float(np.sqrt(np.mean(np.sum(res ** 2, axis=1)))), res


def elements(state, mu: float = MU_BARY) -> dict:
    """a (au), e, inclination to the ecliptic (deg), q, distance from the barycentre, node (deg)."""
    r, v = np.asarray(state[:3]), np.asarray(state[3:])
    ce, se = np.cos(EPS), np.sin(EPS)
    rot = np.array([[1, 0, 0], [0, ce, se], [0, -se, ce]])
    r, v = rot @ r, rot @ v
    rn = np.linalg.norm(r); h = np.cross(r, v)
    energy = v @ v / 2 - mu / rn
    a = -mu / (2 * energy) if energy != 0 else np.inf
    evec = np.cross(v, h) / mu - r / rn
    e = float(np.linalg.norm(evec))
    inc = float(np.degrees(np.arccos(h[2] / np.linalg.norm(h))))
    node = float(np.degrees(np.arctan2(h[0], -h[1])) % 360)
    return dict(a=float(a), e=e, inc=inc, q=float(a * (1 - e)) if np.isfinite(a) else float("nan"), r=float(rn),
                node=node, bound=bool(energy < 0))


# ---------- multi-year: Sun + four giant planets ----------
class Planets:
    """Cubic-spline barycentric positions of the Sun and giant planets over [t_lo, t_hi] (TDB MJD)."""

    def __init__(self, t_lo: float, t_hi: float, step: float = 4.0):
        grid = np.arange(t_lo - 3 * step, t_hi + 3 * step, step)
        t = Time(grid, format="mjd", scale="tdb")
        self.sp = {}
        with solar_system_ephemeris.set("builtin"):
            for body in ("sun", *GM_PLANET):
                self.sp[body] = CubicSpline(grid, get_body_barycentric(body, t).xyz.to(u.au).value.T)

    def accel(self, t, r):
        d = r - self.sp["sun"](t)
        a = -GM_SUN_INNER * d / np.linalg.norm(d) ** 3
        for body, gm in GM_PLANET.items():
            d = r - self.sp[body](t)
            a -= gm * d / np.linalg.norm(d) ** 3
        return a


def predict_nbody(state, t0, t_obs, obs, planets: Planets) -> np.ndarray:
    t_obs = np.asarray(t_obs, float)
    lo, hi = min(t0, t_obs.min()) - 1.0, max(t0, t_obs.max()) + 1.0

    def rhs(t, y):
        return np.concatenate([y[3:], planets.accel(t, y[:3])])

    dense = []
    for end in (lo, hi):
        if end == t0:
            dense.append(None); continue
        dense.append(solve_ivp(rhs, (t0, end), state, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True).sol)

    def pos_at(t):
        out = np.empty((len(t), 3))
        back = t < t0
        if back.any():
            out[back] = dense[0](t[back])[:3].T
        if (~back).any():
            out[~back] = dense[1](t[~back])[:3].T
        return out

    pos = pos_at(t_obs)
    for _ in range(2):
        lt = np.linalg.norm(pos - obs, axis=1) / C_AU_DAY
        pos = pos_at(t_obs - lt)
    d = pos - obs
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def fit_nbody(state0, t0, t_obs, obs, obs_u, planets: Planets | None = None):
    planets = planets or Planets(min(t0, np.min(t_obs)), max(t0, np.max(t_obs)))
    scale = np.array([1, 1, 1, 1e-3, 1e-3, 1e-3])

    def fun(p):
        return resid_arcsec(predict_nbody(p * scale, t0, t_obs, obs, planets), obs_u).ravel()

    sol = least_squares(fun, np.asarray(state0) / scale, method="lm", xtol=1e-12, ftol=1e-12, max_nfev=200)
    res = fun(sol.x).reshape(-1, 2)
    return sol.x * scale, float(np.sqrt(np.mean(np.sum(res ** 2, axis=1)))), res
