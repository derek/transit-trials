"""Gates for two Gaia DR4 wobble searches, written 2026-11-30 before DR4 exists:
  Search 5, giant planets by wobble   (pre-registration ../giants/prereg_gp_v1.yaml, test prefix gp.)
  Search 6, brown dwarf companions    (pre-registration ../browndwarfs/prereg_bd_v1.yaml, test prefix bd.)
Both use the same gates with different numbers. V_GP / V_BD below must equal the `thresholds` block of each
frozen file (test_wobble_gates.py checks it). The numbers were set on Gaia DR3 (training set) and are then
frozen; DR4 is the test set.

Plain words: Gaia sees a star move in a small ellipse because something unseen pulls on it. From the ellipse
size, the period and the star's own mass we get the hidden object's mass. These gates ask, in order:
 W0 is the ellipse measured well?      Halbwachs et al. 2022 parallax cut (parallax/sigma > 20000/P[d]) and DPAC
       significance (a0/sigma_a0, covariance included) >= sig_min. Halbwachs's a0 and eccentricity cuts are NOT used
       (on DR3 they removed GJ 876 b and only 1.7% of orbits; whether an orbit is real is tested by W6 instead)
 W1 is the hidden mass in this search's range?  median of the companion-mass posterior in [m_lo, m_hi) Jupiter masses
       (a fail here alone = 'Outside this search', not a verdict on the star)
 W1b is the mass measured well enough?  16-84% half-width / median <= relerr_max
 W2 is it a known kind of Gaia artefact?  e <= e_max; period not within yr_tol of 1 yr; P_min <= P <= P_max_frac x baseline
 W3 could a second STAR be hiding in the light?  (the main impostor: two similar stars make a SMALL photocentre
       wobble that looks like a planet or brown dwarf)  (a) over-brightness ob against the single-star main sequence at
       the star's BP-RP (an equal pair is 0.75 mag over-bright): ob <= ob_max passes; ob_max < ob <= ob_evolved fails
       only if ob is also > ob_sig x the single-star scatter at that colour, otherwise it is unmeasured (metal-rich
       single M dwarfs sit that high too); ob > ob_evolved (giants, subgiants) = unmeasured; (b) Gaia lists no
       double-lined (SB2) solution for the star; (c) no pair of stars (companion >= 0.08 Msun) fits both the measured
       wobble size and the brightness (stellar_alternative); if one does, W3 passes only when Gaia's own speeds (W4)
       were measured and agree, else unmeasured
 W4 do Gaia's own speed measurements agree?  the star's radial-velocity swing is no bigger than the companion allows
       (epoch RVs: residual chi2 p >= rv_p_min after the predicted orbit; summary stats: not RV-variable by the
       Katz et al. 2023 rule, or swing <= rv_amp_factor x the predicted peak-to-peak); no RVs = unmeasured
 W5 is a neighbour star blending in?  no Gaia source within 2" brighter than G+4; ipd_frac_multi_peak <= ipd_max
 W6 our own refit of DR4 epoch astrometry, from scratch (bh_gb5.refit, unchanged): period within refit_nsig sigma,
       beats all n_shuffle time-shuffled copies, refit mass median in range, each calendar year left out keeps
       a 2-sigma lower fM bound >= jk_frac x the full-data fM
Stars more than ob_under mag BELOW the single-star sequence (white dwarfs, subdwarfs) get no table mass and W3 unmeasured.
Every gate returns 'pass', 'fail' or 'unmeasured'. Missing, NaN or empty input = 'unmeasured', never 'pass'.
NO RUWE cut: an orbit raises RUWE by itself.
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MJ_PER_MSUN = 1047.57
YR = 365.25

V_GP = dict(sig_min=5.0, m_lo=0.0, m_hi=13.0, relerr_max=0.25, e_max=0.90, yr_tol=0.02, P_min=10.0, P_max_frac=1.0,
            ob_max=0.6, ob_sig=2.0, ob_evolved=1.5, ob_under=1.0, rv_p_min=0.001, rv_katz_p=0.01, rv_katz_gof=4.0, rv_katz_n=10, rv_amp_factor=2.0,
            nb_radius_arcsec=2.0, nb_dG=4.0, ipd_max=10.0, refit_nsig=3.0, n_shuffle=200, jk_frac=0.1,
            m1_relerr_table=0.10, m1_relerr_floor=0.05, n_draws=4000)
V_BD = dict(V_GP, m_lo=13.0, m_hi=80.0)

BASELINE_D = {'dr3': 1038.0, 'dr4': 2005.0}   # 2014-07-25 to 2017-05-28 (DR3), to 2020-01-20 (DR4)

# Absolute-G to mass (Msun) main-sequence table, same as wobble.py (Pecaut & Mamajek-like). Used only when FLAME has no mass.
MG_TAB = np.array([0.5, 1.5, 2.5, 3.5, 4.3, 4.7, 5.2, 5.8, 6.5, 7.3, 8.0, 8.8, 9.6, 10.5, 11.5, 12.5, 13.5, 14.5, 15.5])
MS_TAB = np.array([2.3, 1.9, 1.5, 1.25, 1.05, 1.0, .93, .85, .76, .68, .60, .52, .45, .35, .25, .17, .12, .10, .085])


def _n(x):
    try:
        x = float(x)
    except Exception:
        return np.nan
    return x


def _ok(*xs):
    return all(np.isfinite(_n(x)) for x in xs)


# ------------------------------------------------------------------ helpers (pure functions, used by the runner)
def a0_from_ti(A, B, F, G):
    A, B, F, G = (np.asarray(x, float) for x in (A, B, F, G))
    u = (A * A + B * B + F * F + G * G) / 2; v = A * G - B * F
    return np.sqrt(u + np.sqrt(np.clip(u * u - v * v, 0, None)))


def campbell(A, B, F, G):
    """Thiele-Innes -> (a0, i, omega, Omega) in radians. omega/Omega carry the usual astrometric ambiguity
    (omega+pi, Omega+pi gives the same sky motion); RV checks try both."""
    a0 = a0_from_ti(A, B, F, G)
    i = np.arccos(np.clip((A * G - B * F) / a0 ** 2, -1, 1))
    wpO = np.arctan2(B - F, A + G); wmO = np.arctan2(-B - F, A - G)
    w = (wpO + wmO) / 2; O = (wpO - wmO) / 2
    return a0, i, w, O


_LOCUS = None


def ms_locus():
    global _LOCUS
    if _LOCUS is None:
        import pandas as pd
        _LOCUS = pd.read_csv(os.path.join(os.path.dirname(HERE), 'wobble', 'ms_locus_dr3_50pc.csv'), comment='#')
    return _LOCUS


def overbright(bp_rp, MG):
    """(ob, scatter): magnitudes brighter than the single-star main sequence at this colour (positive = over-bright)
    and the single-star scatter there (MAD sigma). NaN outside 0.55 <= bp_rp <= 4.55 or with missing input."""
    c, m = _n(bp_rp), _n(MG)
    L = ms_locus()
    if not _ok(c, m) or c < L.bp_rp.min() or c > L.bp_rp.max():
        return np.nan, np.nan
    return float(np.interp(c, L.bp_rp, L.mg_single) - m), float(np.interp(c, L.bp_rp, L.mad_sigma))


def m1_estimate(s, thr):
    """Host mass and 1-sigma (Msun): FLAME when given for a main-sequence star; else the absolute-G table (+-10%).
    Returns (m1, sig, source) or (nan, nan, reason)."""
    mf, lo, hi, ev = (_n(s.get(k)) for k in ('mass_flame', 'mass_flame_lower', 'mass_flame_upper', 'evolstage_flame'))
    if _ok(mf, lo, hi) and mf > 0 and not (_ok(ev) and ev > 420):
        return mf, max((hi - lo) / 2, thr['m1_relerr_floor'] * mf), 'flame'
    MG = _n(s.get('MG')); ob, _ = overbright(s.get('bp_rp'), MG)
    if _ok(MG, ob) and MG_TAB[0] <= MG <= MG_TAB[-1] and -thr['ob_under'] <= ob <= thr['ob_evolved']:
        # the table is for main-sequence stars only: not for white dwarfs / subdwarfs (far below) or giants (far above)
        m = float(np.interp(MG, MG_TAB, MS_TAB))
        return m, thr['m1_relerr_table'] * m, 'mg_table'
    return np.nan, np.nan, 'no host mass'


def solve_m2(fM, M1):
    """Vectorised: M2 with M2^3/(M1+M2)^2 = fM (Msun). Bisection; NaN where inputs are bad."""
    fM = np.asarray(fM, float); M1 = np.asarray(M1, float) * np.ones_like(fM)
    good = np.isfinite(fM) & np.isfinite(M1) & (fM > 0) & (M1 > 0)
    lo = np.full(fM.shape, 1e-9); hi = np.full(fM.shape, 1e3)
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        below = mid ** 3 / (M1 + mid) ** 2 < np.where(good, fM, 1.0)
        lo = np.where(below, mid, lo); hi = np.where(below, hi, mid)
    out = 0.5 * (lo + hi)
    out[~good] = np.nan
    return out


def mass_posterior(s, thr, seed=1):
    """Monte Carlo companion mass (MJ), dark companion assumed (a glowing companion would make the true mass LARGER,
    which W3/W4 test). a0 is drawn from N(a0, a0/significance), using DPAC's significance because it carries the full
    Thiele-Innes covariance (drawing the four elements independently overstates the error several-fold at low
    significance: DR3 rehearsal, BD-17 63 b 9.5 vs 1.7); parallax, period and host mass drawn independently.
    Returns dict med, p16, p84, lo2s, hi2s, relerr, a0, inc_deg, K_pred (km/s; 2K = peak-to-peak), m1, m1_src."""
    ks = ('a_thiele_innes', 'b_thiele_innes', 'f_thiele_innes', 'g_thiele_innes')
    need = [s.get(k) for k in ks] + [s.get('parallax'), s.get('parallax_error'), s.get('period'), s.get('significance')]
    m1, m1s, src = m1_estimate(s, thr)
    if not _ok(*need, m1, m1s) or _n(s['parallax']) <= 0 or _n(s['period']) <= 0 or _n(s['significance']) <= 0:
        return dict(med=np.nan, relerr=np.nan, m1=m1, m1_src=src)
    a0c, inc, w, O = campbell(*(_n(s[k]) for k in ks))
    rs = np.random.default_rng(seed); n = thr['n_draws']
    a0 = rs.normal(float(a0c), float(a0c) / _n(s['significance']), n)
    pl = rs.normal(_n(s['parallax']), _n(s['parallax_error']), n)
    pe = _n(s.get('period_error')); pe = pe if np.isfinite(pe) else 0.0
    P = rs.normal(_n(s['period']), pe, n) / YR
    M1 = rs.normal(m1, m1s, n)
    ok = (pl > 0) & (P > 0) & (M1 > 0) & (a0 > 0)
    fM = np.where(ok, (np.where(ok, a0, 1) / np.where(ok, pl, 1)) ** 3 / np.where(ok, P, 1) ** 2, np.nan)
    m2 = solve_m2(fM, M1) * MJ_PER_MSUN
    m2 = m2[np.isfinite(m2)]
    if len(m2) < 0.9 * n:
        return dict(med=np.nan, relerr=np.nan, m1=m1, m1_src=src)
    p = np.percentile(m2, [2.275, 15.865, 50, 84.135, 97.725])
    e = _n(s.get('eccentricity')); e = e if np.isfinite(e) else 0.0
    K = 2 * np.pi * (a0c / _n(s['parallax'])) * abs(np.sin(inc)) / ((_n(s['period']) / YR) * np.sqrt(1 - e * e)) * 4.74047
    return dict(med=p[2], p16=p[1], p84=p[3], lo2s=p[0], hi2s=p[4], relerr=(p[3] - p[1]) / 2 / p[2],
                a0=float(a0c), inc_deg=float(np.degrees(inc)), K_pred=float(K), m1=m1, m1_src=src)


def stellar_alternative(s, thr):
    """Could a glowing STAR companion (>= 0.08 Msun) explain the same photocentre wobble and the star's brightness?
    Two similar stars move their shared light centre only a little, so a star pair can mimic a light dark companion.
    For a mass ratio q: iterate the primary's own brightness (combined light minus the companion's, both from the
    main-sequence table), predict the photocentre size a0(q) = a_rel (M2/(M1+M2) - F2/(F1+F2)) x parallax and the extra
    brightness 2.5 log10(1 + F2/F1). Every q in [0.08/M1, 1] where a0(q) equals the measured a0 (sign changes on a fine
    grid, refined by bisection) is a candidate pair; the alternative is ALLOWED if any of them has extra brightness within
    ob_sig x the single-star scatter of the measured over-brightness. Returns (allowed True/False, q) or (None, nan)."""
    MG = _n(s.get('MG')); ks = ('a_thiele_innes', 'b_thiele_innes', 'f_thiele_innes', 'g_thiele_innes')
    P, plx, sig = _n(s.get('period')), _n(s.get('parallax')), _n(s.get('significance'))
    ob, sc = overbright(s.get('bp_rp'), MG)
    if not _ok(MG, P, plx, sig, ob, sc, *[s.get(k) for k in ks]) or plx <= 0 or sig <= 0 or P <= 0:
        return None, np.nan
    a0 = float(a0_from_ti(*(_n(s[k]) for k in ks)))
    if not np.isfinite(float(np.interp(MG, MG_TAB, MS_TAB, left=np.nan, right=np.nan))):
        return None, np.nan

    def pair(q):
        mg1 = MG; m1 = m2 = fr = np.nan
        for _ in range(12):
            m1 = float(np.interp(mg1, MG_TAB, MS_TAB, left=np.nan, right=np.nan))
            if not np.isfinite(m1):
                return np.nan, np.nan, np.nan
            m2 = q * m1
            fr = 0.0 if m2 < MS_TAB[-1] else 10 ** (-0.4 * (float(np.interp(m2, MS_TAB[::-1], MG_TAB[::-1])) - mg1))
            mg1 = MG + 2.5 * np.log10(1 + fr)
        a_rel = ((m1 + m2) * (P / YR) ** 2) ** (1 / 3)
        return a_rel * abs(m2 / (m1 + m2) - fr / (1 + fr)) * plx - a0, 2.5 * np.log10(1 + fr), m2

    qs = np.linspace(0.01, 1.0, 991)
    vals = [pair(q) for q in qs]
    d = np.array([v[0] for v in vals]); m2s = np.array([v[2] for v in vals])
    roots = []
    for k in range(len(qs) - 1):
        if not (np.isfinite(d[k]) and np.isfinite(d[k + 1])) or m2s[k + 1] < 0.08:
            continue
        if d[k] == 0 or d[k] * d[k + 1] < 0:
            lo, hi = qs[k], qs[k + 1]
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                if np.sign(pair(mid)[0]) == np.sign(pair(lo)[0]):
                    lo = mid
                else:
                    hi = mid
            roots.append(0.5 * (lo + hi))
    for q in roots:
        _, obp, m2 = pair(q)
        if m2 >= 0.08 and abs(obp - ob) <= thr['ob_sig'] * sc:
            return True, float(q)
    return False, (float(roots[0]) if roots else np.nan)


def rv_epoch_p(t, rv, err, s):
    """Epoch RVs vs the radial-velocity curve the wobble orbit predicts (systemic speed free, both omega choices).
    Returns the better chi2 p-value, or NaN if fewer than 6 usable epochs or orbit facts missing."""
    from scipy.stats import chi2 as C2
    t, rv, err = (np.asarray(x, float) for x in (t, rv, err))
    g = np.isfinite(t) & np.isfinite(rv) & np.isfinite(err) & (err > 0)
    need = ('period', 'eccentricity', 't_periastron', 'parallax', 'a_thiele_innes', 'b_thiele_innes', 'f_thiele_innes', 'g_thiele_innes')
    if g.sum() < 6 or not _ok(*[s.get(k) for k in need]):
        return np.nan
    t, rv, err = t[g], rv[g], err[g]
    P, e, tp = _n(s['period']), _n(s['eccentricity']), _n(s['t_periastron'])
    a0, inc, w, _ = campbell(*(_n(s[k]) for k in ('a_thiele_innes', 'b_thiele_innes', 'f_thiele_innes', 'g_thiele_innes')))
    K = 2 * np.pi * (a0 / _n(s['parallax'])) * abs(np.sin(inc)) / ((P / YR) * np.sqrt(1 - e * e)) * 4.74047
    M = 2 * np.pi * (t - tp) / P
    E = M.copy()
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    best = np.nan
    for ww in (w, w + np.pi):
        model = K * (np.cos(nu + ww) + e * np.cos(ww))
        wt = 1 / err ** 2
        gam = np.sum((rv - model) * wt) / wt.sum()
        c2 = np.sum(((rv - model - gam) / err) ** 2)
        p = float(C2.sf(c2, len(rv) - 1))
        best = p if not np.isfinite(best) else max(best, p)
    return best


# ------------------------------------------------------------------ gates
def gates(s, thr, release='dr4'):
    """s: one orbit + side facts (+ 'mass' from mass_posterior, optional 'rv_epoch_p', 'sb2', 'nb_bright_within_2as', 'refit').
    Returns list of (gate, status, value)."""
    out = []
    P = _n(s.get('period'))
    ms = s.get('mass') or {}
    # W0
    need = ('parallax', 'parallax_error', 'significance')
    if not (_ok(P, *[s.get(k) for k in need]) and P > 0 and _n(s['parallax_error']) > 0):
        out.append(('W0 orbit quality', 'unmeasured', None))
    else:
        h = _n(s['parallax']) / _n(s['parallax_error']) > 20000 / P and _n(s['significance']) >= thr['sig_min']
        out.append(('W0 orbit quality', 'pass' if h else 'fail', _n(s['significance'])))
    # W1
    med, rel = _n(ms.get('med')), _n(ms.get('relerr'))
    if not _ok(med, rel):
        out.append(('W1 mass in range', 'unmeasured', None))
    else:
        out.append(('W1 mass in range', 'pass' if thr['m_lo'] <= med < thr['m_hi'] else 'fail', med))
    if not _ok(rel):
        out.append(('W1b mass precise', 'unmeasured', None))
    else:
        out.append(('W1b mass precise', 'pass' if rel <= thr['relerr_max'] else 'fail', rel))
    # W2
    e = _n(s.get('eccentricity')); base = BASELINE_D.get(release, np.nan)
    if not _ok(e, P, base):
        out.append(('W2 not a Gaia artefact', 'unmeasured', None))
    else:
        bad = (e > thr['e_max'] or abs(P / YR - 1) < thr['yr_tol'] or P < thr['P_min'] or P > thr['P_max_frac'] * base)
        out.append(('W2 not a Gaia artefact', 'fail' if bad else 'pass', P))
    # W4 (computed first: W3's twin check may use it)
    K = _n(ms.get('K_pred')); pe = _n(s.get('rv_epoch_p'))
    pv, gof, nt, amp = (_n(s.get(k)) for k in ('rv_chisq_pvalue', 'rv_renormalised_gof', 'rv_nb_transits', 'rv_amplitude_robust'))
    if _ok(pe):
        w4 = ('W4 speeds agree', 'pass' if pe >= thr['rv_p_min'] else 'fail', pe)
    elif _ok(pv, gof, nt, amp, K) and nt >= thr['rv_katz_n']:
        variable = pv < thr['rv_katz_p'] and gof > thr['rv_katz_gof']
        ok = (not variable) or amp <= thr['rv_amp_factor'] * 2 * K
        w4 = ('W4 speeds agree', 'pass' if ok else 'fail', amp / (2 * K) if K > 0 else np.inf)
    else:
        w4 = ('W4 speeds agree', 'unmeasured', None)
    # W3
    ob, sc = overbright(s.get('bp_rp'), s.get('MG')); sb2 = s.get('sb2')
    if sb2 is True:
        out.append(('W3 no hidden star', 'fail', 'SB2'))
    elif not _ok(ob, sc) or sb2 is not False:
        out.append(('W3 no hidden star', 'unmeasured', ob if _ok(ob) else None))
    elif ob < -thr['ob_under']:
        out.append(('W3 no hidden star', 'unmeasured', ob))   # far below the main sequence (white dwarf, subdwarf): n/a
    elif ob <= thr['ob_max']:
        w1 = next(x for g, x, _ in out if g == 'W1 mass in range')
        alt, q = (None, np.nan) if w1 == 'fail' else stellar_alternative(s, thr)   # outside the range: not needed (speed)
        if alt is None:
            out.append(('W3 no hidden star', 'unmeasured', ob))
        elif alt and w4[1] != 'pass':
            out.append(('W3 no hidden star', 'unmeasured', ob))   # a star pair (mass ratio q) fits too; Gaia RVs can't tell
        else:
            out.append(('W3 no hidden star', 'pass', ob))
    elif ob > thr['ob_evolved'] or ob <= thr['ob_sig'] * sc:
        out.append(('W3 no hidden star', 'unmeasured', ob))   # giant/subgiant, or within single-star scatter: can't tell
    else:
        out.append(('W3 no hidden star', 'fail', ob))
    out.append(w4)
    # W5
    nb, ipd = s.get('nb_bright_within_2as'), _n(s.get('ipd_frac_multi_peak'))
    if nb not in (True, False) or not _ok(ipd):
        out.append(('W5 no blending neighbour', 'unmeasured', None))
    else:
        out.append(('W5 no blending neighbour', 'fail' if (nb is True or ipd > thr['ipd_max']) else 'pass', ipd))
    # W6
    rf = s.get('refit')
    keys = ('period', 'period_err', 'fM', 'dchi2', 'shuffle_max_dchi2', 'jackknife_min_fM_lo2s', 'm2_med_mj')
    if not isinstance(rf, dict) or not _ok(*[rf.get(k) for k in keys], s.get('period_error')) \
            or not _n(rf.get('n_shuffle')) >= thr['n_shuffle'] or not _n(rf.get('fM')) > 0:
        out.append(('W6 own refit holds', 'unmeasured', None))
    else:
        dP = abs(_n(rf['period']) - P) / np.hypot(_n(rf['period_err']), _n(s['period_error']))
        ok = (dP <= thr['refit_nsig'] and _n(rf['dchi2']) > _n(rf['shuffle_max_dchi2'])
              and thr['m_lo'] <= _n(rf['m2_med_mj']) < thr['m_hi']
              and _n(rf['jackknife_min_fM_lo2s']) >= thr['jk_frac'] * _n(rf['fM']))
        out.append(('W6 own refit holds', 'pass' if ok else 'fail', dP))
    return out


CORE = ('W0 orbit quality', 'W1 mass in range', 'W1b mass precise', 'W2 not a Gaia artefact', 'W3 no hidden star', 'W5 no blending neighbour')


def tier(res):
    """Project ladder; never 'planet', 'confirmed' or 'validated'. Highest tier this search can give is Vetted."""
    st = {g: s for g, s, _ in res}
    fails = [g for g, s in st.items() if s == 'fail']
    if 'W1 mass in range' in fails:
        return 'Outside this search'     # the mass belongs to the other search (or is a star): this search gives no verdict
    if fails:
        return 'Ruled out'
    if any(st[g] != 'pass' for g in CORE):
        return 'Unconfirmed signal'
    if st['W4 speeds agree'] != 'pass' or st['W6 own refit holds'] != 'pass':
        return 'Weak candidate'
    return 'Vetted'
