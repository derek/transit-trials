"""TTS-0307: a fast fitted planet-plus-moon model (linear least squares on a grid of moon orbits).

    prep = prepare(t, f, tc, case)                 # windows, tables; None-like if < MIN_TRANSITS usable
    out = fit(prep)                                # dict(dchi2=..., q=..., area=..., a_m=..., t_m=..., phase0=..., incl=..., n_used=...)

Model per transit i (flux flattened by a straight line fitted outside the window), around the catalogue planet template P(tau):
  planet-only (always): depth scale, constant shift, period error (shift growing with transit number), one common stretch;
  moon: q * [ -(X_i/v) P'(tau) - (vx_i/v) tau P'(tau) ]  (the tug; X_i, vx_i = moon position/speed along the path at transit i)
        + area * m_b(tau + X_i/v)                         (the moon's own dip, opposite side, b = |b_planet + Y_i|)
  with 0 <= q <= 0.1 (mass ratio) and 0 <= area <= a quarter of the planet's (moon radius / star radius, squared). For each moon orbit on the grid the two moon numbers
  are solved exactly; the statistic is the largest drop in chi-squared over the planet-only fit.
Left out (speed): the moon dip's length change from the moon's own speed, the planet's impact-parameter change, overlap of the dips.
"""
import numpy as np
from transit import moons

MIN_TRANSITS = 2
B_STEP = 0.1
N_PHASE, INCLS = 16, np.radians([-30., -15., 0., 15., 30.])
MASS_LO, MASS_HI = 1 / 3., 4.0          # the moon period may be anything a planet mass in this range (x the rule) allows
SEP_LO, SEP_HI, N_SEP = 0.05, 0.5, 14   # moon distance grid, in Hill radii of the rule mass (upper end uses the heavier Hill radius)
OVERSAMPLE = 2.0
Q_MAX = 0.1                             # a moon above a tenth of its planet's mass is not a moon
AREA_MAX_FRAC = 0.25                    # moon radius at most half the planet's (area = 0.25 of the planet's)


def _moon_templates(c, g, tau):
    """Unit moon dip (flux deficit / (r_moon/r_star)^2) on times tau, for each impact parameter on the grid."""
    k0 = 0.01
    out = []
    for b in np.arange(0, 1.0 + 1e-9, B_STEP):
        fl = moons._body(tau, 0.0, g['P'], k0, g['a_rs'], b, c.u)
        out.append((fl - 1.0) / k0 ** 2)
    return np.array(out)


def prepare(t, f, tc, c):
    g = moons._geometry(c)
    dur, H = g['dur_d'], moons.window_half_days(c)
    base = max(1.0, 1.5 * dur)
    cad = float(np.median(np.diff(t)))
    tau_t, f_t = moons.planet_template(c, half_d=H + 1.0)
    dP = np.gradient(f_t, tau_t)
    K = int(np.ceil(H / cad))
    nk = 2 * K + 1
    r_hill = g['r_hill_au'] * moons.AU_RSUN / c.r_star            # stellar radii, for the rule mass
    a_max = SEP_HI * r_hill * MASS_HI ** (1 / 3.)
    Lmax = int(np.ceil(a_max / g['v_p'] / cad)) + 1
    J = int(np.ceil(0.75 * dur / cad)) + 2
    nb = int(round(1.0 / B_STEP)) + 1
    rows, sig2 = [], []
    for n, x in enumerate(tc):
        m = np.abs(t - x) <= H + base
        if m.sum() < 0.8 * (2 * (H + base) / cad):
            continue
        tt, ff = t[m] - x, f[m]
        out = np.abs(tt) > H
        if out.sum() < 10 or (tt[out] < 0).sum() < 5 or (tt[out] > 0).sum() < 5:
            continue
        ff = ff / np.polyval(np.polyfit(tt[out], ff[out], 1), tt)
        sig2.append(np.var(ff[out]))
        ins = ~out
        k = np.round(tt[ins] / cad).astype(int)
        ok = np.abs(k) <= K
        k, tin, fin = k[ok], tt[ins][ok], ff[ins][ok]
        eps = float(np.mean(tin - k * cad))
        rows.append((n, x, k, tin, fin, eps))
    if len(rows) < MIN_TRANSITS:
        return dict(n_used=len(rows), ok=False)
    sigma2 = float(np.mean(sig2))
    N = len(rows)
    nn = np.array([r[0] for r in rows], float)
    nn = (nn - nn.mean()) / max(1.0, np.ptp(nn))
    NN = np.zeros((4, 4)); Ny = np.zeros(4)
    dd = np.zeros(N); de = np.zeros(N); ee = np.zeros(N); dy = np.zeros(N); ey = np.zeros(N)
    Nd = np.zeros((N, 4)); Ne = np.zeros((N, 4))
    nl = 2 * Lmax + 1
    my = np.zeros((N, nb + 1, nl)); mm = np.zeros((N, nb + 1, nl)); dm = np.zeros((N, nb + 1, nl)); em = np.zeros((N, nb + 1, nl))
    Nm = np.zeros((N, nb + 1, nl, 4))
    jj = np.arange(-J, J + 1)
    pad = Lmax + J

    def xc(v, tm):
        # c[L] = sum_k v[k] * tm[k - L], L = -Lmax..Lmax; v on k=-K..K, tm on j=-J..J
        vp = np.concatenate([np.zeros(pad), v, np.zeros(pad)])
        full = np.correlate(vp, tm, mode='valid')          # full[s] = sum_j vp[s + j'] tm[j'],  j' = 0..2J
        # vp index of k is k + K + pad; tm index of j is j + J; k - L = j -> s = k + K + pad - (j + J) = L + K + pad - J
        s = np.arange(-Lmax, Lmax + 1) + K + pad - J
        return full[s]
    for i, (n, x, k, tin, fin, eps) in enumerate(rows):
        idx = k + K
        Pk = np.interp(tin, tau_t, f_t, left=1.0, right=1.0)
        dPk = np.interp(tin, tau_t, dP, left=0.0, right=0.0)
        y = np.zeros(nk); y[idx] = fin - Pk
        mask = np.zeros(nk); mask[idx] = 1.0
        cols = np.zeros((4, nk))
        cols[0, idx] = Pk - 1.0; cols[1, idx] = dPk; cols[2, idx] = nn[i] * dPk; cols[3, idx] = tin * dPk
        d = np.zeros(nk); d[idx] = -dPk
        e = np.zeros(nk); e[idx] = tin * dPk
        NN += cols @ cols.T; Ny += cols @ y
        dd[i], de[i], ee[i], dy[i], ey[i] = d @ d, d @ e, e @ e, d @ y, e @ y
        Nd[i], Ne[i] = cols @ d, cols @ e
        mt = _moon_templates(c, g, jj * cad + eps)           # (nb, 2J+1)
        for ib in range(nb):
            tm = mt[ib]
            my[i, ib] = xc(y, tm); mm[i, ib] = xc(mask, tm * tm); dm[i, ib] = xc(d, tm); em[i, ib] = xc(e, tm)
            for a in range(4):
                Nm[i, ib, :, a] = xc(cols[a], tm)
    return dict(ok=True, n_used=N, sigma2=sigma2, cad=cad, Lmax=Lmax, nb=nb, tcs=np.array([r[1] for r in rows]),
                NNi=np.linalg.pinv(NN), Ny=Ny, dd=dd, de=de, ee=ee, dy=dy, ey=ey, Nd=Nd, Ne=Ne, my=my, mm=mm, dm=dm, em=em, Nm=Nm,
                v_p=g['v_p'], area_max=AREA_MAX_FRAC * g['k'] ** 2, b=c.b, r_hill=r_hill, P=g['P'], mp=moons.HOSTS[c.host]['mp_me'], r_star=c.r_star, span=float(np.ptp(t)))


def _grid(p):
    """(a_m [R*], t_m [d]) pairs."""
    seps = np.exp(np.linspace(np.log(SEP_LO), np.log(SEP_HI * MASS_HI ** (1 / 3.)), N_SEP))
    out = []
    for s in seps:
        a_rs = s * p['r_hill']
        a_au = a_rs * p['r_star'] / moons.AU_RSUN
        tk = lambda m: 365.25 * np.sqrt(a_au ** 3 / (m * moons.MEARTH_MSUN))
        f0, f1 = 1 / tk(p['mp'] * MASS_LO), 1 / tk(p['mp'] * MASS_HI)
        nf = max(2, int(np.ceil((f1 - f0) * p['span'] * OVERSAMPLE)))
        out.append((a_rs, 1 / np.linspace(f0, f1, nf)))
    return out


def fit(p, chunk=400):
    if not p.get('ok'):
        return dict(dchi2=None, n_used=p['n_used'])
    N = p['n_used']; ii = np.arange(N)
    ph0 = np.arange(N_PHASE) * 2 * np.pi / N_PHASE
    dtc = p['tcs'] - p['tcs'][0]
    best = dict(dchi2=-1.0)
    NNi = p['NNi']
    for a_m, tms in _grid(p):
        for c0 in range(0, len(tms), chunk):
            tm = tms[c0:c0 + chunk]
            ph = ph0[None, :, None, None] + 2 * np.pi * dtc[None, None, None, :] / tm[:, None, None, None]      # (T, F, 1, N)
            X = a_m * np.cos(ph); S = a_m * np.sin(ph)
            x = np.broadcast_to(X / p['v_p'], (len(tm), N_PHASE, len(INCLS), N))
            u = np.broadcast_to((S * (2 * np.pi / tm)[:, None, None, None]) / p['v_p'], x.shape)               # -vx/v = +a w sin / v
            bm = np.abs(p['b'] + S * np.sin(INCLS)[None, None, :, None])
            ib = np.where(bm <= 1.0 + B_STEP / 2, np.round(bm / B_STEP).astype(int), p['nb'])                    # last slot = no dip
            ib = np.minimum(ib, p['nb'])
            L = np.clip(np.round(-x / p['cad']).astype(int) + p['Lmax'], 0, 2 * p['Lmax'])
            DD = (x * x * p['dd'] + 2 * x * u * p['de'] + u * u * p['ee']).sum(-1)
            Dy = (x * p['dy'] + u * p['ey']).sum(-1)
            ND = (x[..., None] * p['Nd'] + u[..., None] * p['Ne']).sum(-2)
            MM = p['mm'][ii, ib, L].sum(-1); My = p['my'][ii, ib, L].sum(-1)
            DM = (x * p['dm'][ii, ib, L] + u * p['em'][ii, ib, L]).sum(-1)
            NM = p['Nm'][ii, ib, L].sum(-2)
            NDi = ND @ NNi; NMi = NM @ NNi
            a11 = DD - (NDi * ND).sum(-1); a22 = MM - (NMi * NM).sum(-1); a12 = DM - (NDi * NM).sum(-1)
            r1 = Dy - NDi @ p['Ny']; r2 = My - NMi @ p['Ny']
            tiny = 1e-30
            qm, Am = Q_MAX, p['area_max']

            def gain_of(q, A):
                return 2 * (q * r1 + A * r2) - (a11 * q * q + 2 * a12 * q * A + a22 * A * A)
            det = a11 * a22 - a12 * a12
            okd = det > 1e-12 * np.maximum(a11 * a22, tiny)
            dd_ = np.where(okd, det, 1.0)
            q0 = np.where(okd, (a22 * r1 - a12 * r2) / dd_, -1.0)
            A0 = np.where(okd, (a11 * r2 - a12 * r1) / dd_, -1.0)
            inside = okd & (q0 >= 0) & (q0 <= qm) & (A0 >= 0) & (A0 <= Am)
            cands = []
            for qfix in (0.0, qm):                                   # edges q = 0 and q = q_max: best A on the edge, clipped
                Ae = np.clip((r2 - a12 * qfix) / np.maximum(a22, tiny), 0.0, Am)
                cands.append((np.full_like(Ae, qfix), Ae))
            for Afix in (0.0, Am):
                qe = np.clip((r1 - a12 * Afix) / np.maximum(a11, tiny), 0.0, qm)
                cands.append((qe, np.full_like(qe, Afix)))
            gq, gA = cands[0]
            gbest = gain_of(gq, gA)
            for cq, cA in cands[1:]:
                gc = gain_of(cq, cA)
                better = gc > gbest
                gbest = np.where(better, gc, gbest); gq = np.where(better, cq, gq); gA = np.where(better, cA, gA)
            gin = gain_of(q0, A0)
            gain = np.where(inside, gin, gbest); gq = np.where(inside, q0, gq); gA = np.where(inside, A0, gA)
            k = int(np.argmax(gain))
            if gain.flat[k] > best['dchi2']:
                it, jf, ji = np.unravel_index(k, gain.shape)
                best = dict(dchi2=float(gain.flat[k]), q=float(gq.flat[k]), area=float(gA.flat[k]), a_m=float(a_m), t_m=float(tm[it]), phase0=float(ph0[jf]), incl=float(np.degrees(INCLS[ji])))
    best['dchi2'] = best['dchi2'] / p['sigma2']
    best['n_used'] = N
    best['moon_re'] = float(np.sqrt(max(best.get('area', 0.0), 0.0)) * p['r_star'] * 109.076)
    return best
