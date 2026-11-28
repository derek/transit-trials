"""Gravity (N-body) model of Jitter's eclipse times and eclipse impact parameters.
Three stars: 1 = F star (eclipsed), 2 = red dwarf (in front at primary eclipse), 3 = unseen third star.
rebound, Jacobi elements; sky plane = x,y; observer on +z. Units AU, day, Msun.
Observables per eclipse: mid-eclipse time (incl. light travel time across the outer orbit) and
the sky-projected separation at mid-eclipse in units of the F star's radius (b), with a free scale
(b from the per-eclipse fit uses a fixed shape, so only its changes are trusted, not its zero point)."""
import numpy as np, rebound
G = 2.959122082855911e-4; C = 173.144632674; RSUN = 0.00465046726
TREF = 2700.0
NAMES = ['P1', 'Tc1', 'h1', 'k1', 'i1', 'm3', 'P2', 'Tp2', 'h2', 'k2', 'i2', 'O2', 'bscale']
M1, M2 = 1.45, 0.432          # Triaud et al. 2017 (1.45 +- 0.11, 0.432 +- 0.060)

def kepE(M, e):
    E = M + e * np.sin(M)
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def build(p, m1=None, m2=None, dt=0.1):
    d = dict(zip(NAMES, p)); m1 = M1 if m1 is None else m1; m2 = M2 if m2 is None else m2
    e1 = d['h1'] ** 2 + d['k1'] ** 2; w1 = np.arctan2(d['h1'], d['k1'])
    e2 = d['h2'] ** 2 + d['k2'] ** 2; w2 = np.arctan2(d['h2'], d['k2'])
    nu = np.pi / 2 - w1   # conjunction with star 2 in front (+z): w + nu = pi/2
    Ec = 2 * np.arctan2(np.sqrt(1 - e1) * np.sin(nu / 2), np.sqrt(1 + e1) * np.cos(nu / 2)); Mc = Ec - e1 * np.sin(Ec)
    Ma1 = Mc + 2 * np.pi * (TREF - d['Tc1']) / d['P1']
    Ma2 = 2 * np.pi * (TREF - d['Tp2']) / d['P2']
    sim = rebound.Simulation(); sim.G = G; sim.t = TREF; sim.integrator = 'whfast'; sim.dt = dt
    sim.add(m=m1)
    sim.add(m=m2, P=d['P1'], e=e1, inc=np.radians(d['i1']), Omega=0.0, omega=w1, M=Ma1)
    sim.add(m=d['m3'], P=d['P2'], e=e2, inc=np.radians(d['i2']), Omega=np.radians(d['O2']), omega=w2, M=Ma2)
    sim.move_to_com()
    return sim, d, m1, m2

def fgv(R, V, mu, dt):
    """vectorised Kepler f,g propagation of states R,V (n,3) by dt (n,)."""
    r = np.linalg.norm(R, axis=1); v2 = (V * V).sum(1); a = 1 / (2 / r - v2 / mu); n = np.sqrt(mu / a ** 3)
    rv = (R * V).sum(1); ecE = 1 - r / a; esE = rv / np.sqrt(mu * a); e = np.hypot(ecE, esE); E0 = np.arctan2(esE, ecE)
    M = E0 - esE + n * dt; E = kepE(M, e); dE = E - E0
    f = 1 - a / r * (1 - np.cos(dE)); g = dt + (np.sin(dE) - dE) / n
    X = f[:, None] * R + g[:, None] * V; rn = np.linalg.norm(X, axis=1)
    fd = -np.sqrt(mu * a) / (r * rn) * np.sin(dE); gd = 1 - a / rn * (1 - np.cos(dE))
    return X, fd[:, None] * R + gd[:, None] * V

def states_at(p, tq, m1=None, m2=None, dt=0.1):
    sim, d, m1, m2 = build(p, m1, m2, dt)
    n = len(tq); R = np.zeros((n, 3)); V = np.zeros((n, 3)); Z = np.zeros(n); VZ = np.zeros(n); P3 = np.zeros((n, 6))
    i0 = np.searchsorted(tq, TREF); s2 = sim.copy()
    def grab(s, j):
        a, b, c = s.particles[0], s.particles[1], s.particles[2]
        R[j] = (b.x - a.x, b.y - a.y, b.z - a.z); V[j] = (b.vx - a.vx, b.vy - a.vy, b.vz - a.vz)
        mt = a.m + b.m; Z[j] = (a.m * a.z + b.m * b.z) / mt; VZ[j] = (a.m * a.vz + b.m * b.vz) / mt
        P3[j] = (a.x, a.y, a.z, c.x, c.y, c.z)
    for j in range(i0, n): sim.integrate(tq[j]); grab(sim, j)
    for j in range(i0 - 1, -1, -1): s2.integrate(tq[j]); grab(s2, j)
    return R, V, Z, VZ, P3, d, m1, m2

def predict(p, kk, m1=None, m2=None, dt=0.1, R1=1.42, kind=None):
    """mid-eclipse times (BTJD, as seen) and sky separation / R1 for epochs kk (sorted ints).
    kind: array of 'p' (red dwarf in front) / 's' (F star in front); default all primary."""
    d0 = dict(zip(NAMES, p))
    kk = np.asarray(kk); kind = np.array(['p'] * len(kk)) if kind is None else np.asarray(kind)
    e1 = d0['h1'] ** 2 + d0['k1'] ** 2; w1 = np.arctan2(d0['h1'], d0['k1'])
    # guess for the secondary: Sterne's formula offset from the primary
    def M_of(nu):
        E = 2 * np.arctan2(np.sqrt(1 - e1) * np.sin(nu / 2), np.sqrt(1 + e1) * np.cos(nu / 2)); return E - e1 * np.sin(E)
    off_s = d0['P1'] / (2 * np.pi) * np.mod(M_of(1.5 * np.pi - w1) - M_of(0.5 * np.pi - w1), 2 * np.pi)
    tg = d0['Tc1'] + kk * d0['P1'] + np.where(kind == 's', off_s, 0.)
    o = np.argsort(tg); tgs = tg[o]
    R, V, Z, VZ, P3, d, m1, m2 = states_at(p, tgs, m1, m2, dt)
    mu = G * (m1 + m2); tau = np.zeros(len(tgs))
    for _ in range(8):
        X, Vx = fgv(R, V, mu, tau)
        r3 = np.linalg.norm(X, axis=1) ** 3
        g1 = X[:, 0] * Vx[:, 0] + X[:, 1] * Vx[:, 1]
        dg = Vx[:, 0] ** 2 + Vx[:, 1] ** 2 - mu * (X[:, 0] ** 2 + X[:, 1] ** 2) / r3
        step = -g1 / dg; step = np.clip(step, -0.1, 0.1); tau += step
        if np.max(np.abs(step)) < 1e-8: break
    X, Vx = fgv(R, V, mu, tau)
    front = np.where(kind[o] == 's', X[:, 2] < 0, X[:, 2] > 0)
    if not np.all(front) or np.max(np.abs(tau)) > 1.5 or not np.all(np.isfinite(tau)): return None, None
    t_obs = tgs + tau + (Z + VZ * tau) / C
    b = np.hypot(X[:, 0], X[:, 1]) / (R1 * RSUN)
    out_t = np.empty_like(t_obs); out_b = np.empty_like(b); out_t[o] = t_obs; out_b[o] = b
    return out_t, out_b

def stability(p, m1=M1, m2=M2):
    """Mardling & Aarseth (2001) critical outer/inner period-ratio check; >1 = stable by that rule."""
    d = dict(zip(NAMES, p)); e2 = d['h2'] ** 2 + d['k2'] ** 2
    a1 = (G * (m1 + m2) * (d['P1'] / 2 / np.pi) ** 2) ** (1 / 3); a2 = (G * (m1 + m2 + d['m3']) * (d['P2'] / 2 / np.pi) ** 2) ** (1 / 3)
    q = d['m3'] / (m1 + m2)
    crit = 2.8 * (1 + q) ** 0.4 * (1 + e2) ** 0.4 * (1 - e2) ** -1.2 * (1 - 0.3 * 0 / 180.)
    return (a2 / a1) / crit
