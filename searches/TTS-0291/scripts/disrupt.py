"""TTS-0291 disruption Monte Carlo (frozen design in ../PLAN.md).

Units: parsec, km/s, solar masses; time unit pc/(km/s) = 0.9778 Myr.
State per binary = (a, e). Each kick: a random orbital phase and orientation give relative position r and velocity v;
the kick changes v; new (a, e) from the new energy and angular momentum. Impulse approximation.
"""
import numpy as np

G = 4.30091e-3            # pc (km/s)^2 / Msun
AU = 4.8481368e-6         # pc
MYR = 1.0227              # time units per Myr (1 unit = 0.9778 Myr)
SIG = 150.0               # 1-D dispersion of the relative speed, km/s
V_VOL_INV = np.sqrt(2 / np.pi) / SIG   # <1/V> for a Maxwellian of the encounter population
EPS = 0.2                 # one-encounter kick / orbital speed above which an encounter is followed explicitly


def _rot(rng, n):
    q = rng.normal(size=(n, 4)); q /= np.linalg.norm(q, axis=1)[:, None]
    w, x, y, z = q.T
    R = np.empty((n, 3, 3))
    R[:, 0, 0] = 1 - 2 * (y * y + z * z); R[:, 0, 1] = 2 * (x * y - z * w); R[:, 0, 2] = 2 * (x * z + y * w)
    R[:, 1, 0] = 2 * (x * y + z * w); R[:, 1, 1] = 1 - 2 * (x * x + z * z); R[:, 1, 2] = 2 * (y * z - x * w)
    R[:, 2, 0] = 2 * (x * z - y * w); R[:, 2, 1] = 2 * (y * z + x * w); R[:, 2, 2] = 1 - 2 * (x * x + y * y)
    return R


def _kepler(M, e):
    E = M + e * np.sin(M)
    for _ in range(12):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def _state(rng, a, e, mtot):
    """Random phase and orientation: relative position r and velocity v vectors."""
    n = len(a)
    M = rng.uniform(0, 2 * np.pi, n)
    E = _kepler(M, e)
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E)
    r = a * (1 - e * np.cos(E))
    k = np.sqrt(G * mtot * a)
    vx = -k / r * np.sin(E); vy = k * np.sqrt(1 - e * e) / r * np.cos(E)
    R = _rot(rng, n)
    pos = np.einsum('nij,nj->ni', R, np.c_[x, y, np.zeros(n)])
    vel = np.einsum('nij,nj->ni', R, np.c_[vx, vy, np.zeros(n)])
    return pos, vel, r


def _elements(pos, vel, mtot):
    r = np.linalg.norm(pos, axis=1)
    En = 0.5 * (vel ** 2).sum(1) - G * mtot / r
    h = np.cross(pos, vel)
    h2 = (h ** 2).sum(1)
    bound = En < 0
    a = np.where(bound, -G * mtot / (2 * np.where(bound, En, -1)), np.inf)
    e2 = 1 + 2 * En * h2 / (G * mtot) ** 2
    e = np.sqrt(np.clip(e2, 0, 0.99999))
    return a, e, bound


def _perp_basis(rng, n):
    V = rng.normal(size=(n, 3)); V /= np.linalg.norm(V, axis=1)[:, None]
    t = np.where(np.abs(V[:, [0]]) < 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    e1 = np.cross(V, t); e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(V, e1)
    return V, e1, e2


def simulate(n, T_gyr, rho_star, rho_dm, f, M_dm, mtot, seed, a_lo=1.5e3, a_hi=1e6, m_star=0.5, slices=500):
    """Returns arrays (a0_AU, survived, s_final_AU). Perturbers: stars (m_star, rho_star) and dark objects (M_dm, f*rho_dm)."""
    rng = np.random.default_rng(seed)
    a = 10 ** rng.uniform(np.log10(a_lo), np.log10(a_hi), n) * AU
    a0 = a.copy()
    e = np.sqrt(rng.uniform(0, 1, n))                 # thermal: f(e)=2e
    r_tide = 1.7 * mtot ** (1 / 3)                    # pc
    alive = a * (1 + e) < r_tide
    perts = []
    if rho_star > 0:
        perts.append((m_star, rho_star / m_star))
    if f > 0 and rho_dm > 0:
        perts.append((M_dm, f * rho_dm / M_dm))
    Ts = T_gyr * 1000 * MYR / slices                  # time units per slice
    Vmean = 2 * np.sqrt(2 / np.pi) * SIG              # mean speed of a Maxwellian of 1-D dispersion SIG
    Veff = 1.0 / V_VOL_INV
    for _ in range(slices):
        idx = np.where(alive)[0]
        if len(idx) == 0:
            break
        for (Mp, npc) in perts:
            GM2 = 2 * G * Mp
            idx = np.where(alive)[0]
            if len(idx) == 0:
                break
            # --- Gaussian part (weak encounters)
            pos, vel, r = _state(rng, a[idx], e[idx], mtot)
            vc = np.sqrt(G * mtot / a[idx])
            bexp = GM2 / (Veff * EPS * vc)
            near = np.where(r > bexp, 2 * np.log(np.maximum(r / bexp, 1.0)), 0.0)      # two stars, b_exp..r
            bt = np.maximum(r, bexp)
            tid = (2.0 / 3.0) * r ** 2 / bt ** 2
            var = np.pi * npc * Ts * GM2 ** 2 / Veff * (2 * near + tid)             # sum |dv|^2, per slice
            V, e1, e2 = _perp_basis(rng, len(idx))
            sd = np.sqrt(var / 2)[:, None]
            dv = sd * (rng.normal(size=(len(idx), 1)) * e1 + rng.normal(size=(len(idx), 1)) * e2)
            a[idx], e[idx], bound = _elements(pos, vel + dv, mtot)
            alive[idx] &= bound
            # --- explicit strong encounters
            idx = np.where(alive)[0]
            if len(idx) == 0:
                break
            vc = np.sqrt(G * mtot / a[idx])
            bexp = GM2 / (Veff * EPS * vc)
            modeA = bexp < 0.25 * a[idx]                     # strong encounters are with one star only
            R = np.where(modeA, bexp, bexp + a[idx] * (1 + e[idx]) / 2)
            area = np.where(modeA, 2 * np.pi * bexp ** 2, np.pi * R ** 2)
            lam = npc * Vmean * Ts * area
            cnt = rng.poisson(lam)
            for j in range(int(cnt.max()) if len(cnt) else 0):
                sel = np.where(cnt > j)[0]
                ii = idx[sel]
                keep = alive[ii]
                ii, sel = ii[keep], sel[keep]
                if len(ii) == 0:
                    continue
                mA = modeA[sel]
                pos, vel, r = _state(rng, a[ii], e[ii], mtot)
                bx = bexp[sel]; Rb = R[sel]
                V, e1, e2 = _perp_basis(rng, len(ii))
                g = rng.gamma(2.0, 1.0, len(ii)); Vs = SIG * np.sqrt(2 * g)      # flux-weighted Maxwellian
                rho_ = Rb * np.sqrt(rng.uniform(0, 1, len(ii))); ph = rng.uniform(0, 2 * np.pi, len(ii))
                off = np.c_[rho_ * np.cos(ph), rho_ * np.sin(ph)]
                def perp(x):
                    return np.c_[(x * e1).sum(1), (x * e2).sum(1)]
                p1 = perp(-0.5 * pos); p2 = perp(0.5 * pos)
                star2 = rng.uniform(size=len(ii)) < 0.5
                # mode A: impact position is the offset from star 1 or star 2; mode B: offset from the centre
                centre = np.where(mA[:, None], np.where(star2[:, None], p2, p1), 0.0)
                bc2 = centre + off
                b1 = bc2 - p1; b2 = bc2 - p2
                d1 = np.linalg.norm(b1, axis=1); d2 = np.linalg.norm(b2, axis=1)
                acc = np.where(mA, True, (d1 < bx) | (d2 < bx) | (rho_ < bx))
                d1 = np.maximum(d1, 1e-12); d2 = np.maximum(d2, 1e-12)
                g1 = b1 / (d1 ** 2)[:, None]; g2 = b2 / (d2 ** 2)[:, None]
                dv2 = (GM2 / Vs)[:, None] * (g2 - g1)
                dv = dv2[:, [0]] * e1 + dv2[:, [1]] * e2
                dv = np.where(acc[:, None], dv, 0.0)
                an, en, bd = _elements(pos, vel + dv, mtot)
                a[ii], e[ii] = an, en
                alive[ii] &= bd
        # tidal truncation
        alive &= (a * (1 + e) < r_tide)
    # observe at random phase and orientation
    surv = alive.copy()
    s = np.full(n, np.nan)
    idx = np.where(surv)[0]
    if len(idx):
        _, _, r = _state(rng, a[idx], e[idx], mtot)
        mu = rng.uniform(-1, 1, len(idx))
        s[idx] = r * np.sqrt(1 - mu ** 2) / AU
    return a0 / AU, surv, s
