"""The timing model: a straight eclipse schedule plus the light-travel-time orbit of the pair round the system's
centre (Irwin 1952), the second eclipse with its own constant offset.

    T(n) = T0 + P n + [second: dS] + A [ (1 - e^2) / (1 + e cos v) sin(v + w) + e sin w ]

A = a12 sin(i) / c in minutes; v is the true anomaly of the outer orbit at T(n); w the argument of periastron of
the PAIR's orbit (z away from Earth: positive A sin(v + w) = pair farther away = eclipses late).
Parameters (vector order NAMES): sqrt(e) cos w and sqrt(e) sin w, so that e near 0 samples fairly.
The gravitational ('dynamical') delay is left out: it is P1^2 / P2 times smaller (checked in dynamical.py)."""
import numpy as np
NAMES = ['T0', 'P', 'dS', 'P2', 'tp', 'A', 'sqecw', 'sqesw', 'lnjit']
DAY = 1440.0


def kepler(M, e):
    E = M + e * np.sin(M)
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def true_anom(t, P2, tp, e):
    M = np.mod(2 * np.pi * (t - tp) / P2, 2 * np.pi)
    E = kepler(M, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def ew(p):
    e = p[6] ** 2 + p[7] ** 2
    return e, np.arctan2(p[7], p[6])


def ltte_min(p, t):
    e, w = ew(p); P2, tp, A = p[3], p[4], p[5]
    v = true_anom(t, P2, tp, e)
    return A * ((1 - e * e) / (1 + e * np.cos(v)) * np.sin(v + w) + e * np.sin(w))


def schedule(p, n, sec):
    return p[0] + p[1] * n + p[2] * sec


def model(p, n, sec):
    t = schedule(p, n, sec)
    return t + ltte_min(p, t) / DAY


def resid_min(p, n, sec, T):
    return (T - model(p, n, sec)) * DAY


def lnlike(p, n, sec, T, err_min):
    r = resid_min(p, n, sec, T); s2 = err_min ** 2 + np.exp(2 * p[8])
    return -0.5 * np.sum(r * r / s2 + np.log(2 * np.pi * s2))


def lnprior(p, P2max):
    e = p[6] ** 2 + p[7] ** 2
    if not (0 <= e < 0.95 and 50 < p[3] < P2max and p[5] > 0 and -8 < p[8] < 3): return -np.inf
    return 0.0
