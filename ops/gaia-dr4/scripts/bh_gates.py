"""Gates for the Gaia DR4 dark heavy companion (black hole) search, "Search 4".
Pre-registered in discovery-gaia-dr4/blackholes/prereg_bh_v1.yaml (frozen 2026-11-28, before DR4).
Numbers below must equal that file; test_bh_gates.py checks it.

Every gate returns 'pass', 'fail' or 'unmeasured'. A missing, NaN or empty input is
'unmeasured', never 'pass', and an unmeasured gate stops the star from reaching a higher tier.

 GB0 orbit quality: Halbwachs et al. 2022 cuts (parallax, a0 and eccentricity precision vs period)
     and significance (a0 / sigma_a0) >= 10
 GB1 dark mass bound: lower 2-sigma bound of the mass function fM = (a0/parallax)^3 / P_yr^2 > 3 Msun.
     fM is a lower limit on a dark companion's mass whatever the visible star's mass, and if the
     companion gives light the real mass is larger still. 1-3 Msun = 'mass_gap' tier (info, not a BH)
 GB2 known Gaia orbit artefacts: eccentricity <= 0.90; period not within 5% of 1 yr (where the orbit and
     the parallax motion blur together). Half a year is NOT excluded: BH1's period is 185.6 d
 GB3 light budget: a close pair of equal main-sequence stars sharing the minimum companion mass
     (the faintest two-star way to fake a dark companion; one star is brighter) would give at least
     2x the visible star's luminosity, so it could not hide in the star's light. Hiding it in four or
     more stars is left to the expensive checks (single-star SED fit to XP spectra, UV excess)
 GB4 speeds agree: Gaia's measured speed swing matches the swing the wobble orbit predicts
     (epoch RVs: ptp_obs >= 0.5 ptp_pred at the same times; summary only: rv_amplitude_robust >=
     0.3 x 2K with >= 6 RV transits)
 GB5 our own refit of DR4 epoch astrometry, started from scratch: period within 3 sigma of DPAC's,
     fM lower bound still > 3 Msun, beats every one of 200 time-shuffled copies, and survives
     dropping each calendar year in turn
 GB6 blend: no Gaia source within 2" brighter than G_target + 4; ipd_frac_multi_peak <= 10
NO RUWE cut: an orbit this large raises RUWE (BH1 7.6, BH2 9.2, BH3 3.4 in DR3); RUWE < 1.4 would
delete all three known black holes.
"""
import numpy as np

V1 = dict(sig_min=10.0, fM_bh=3.0, fM_gap=1.0, e_max=0.90, yr_tol=0.05, light_factor=2.0, n_split=2,
          rv_ptp_ratio=0.5, rv_amp_ratio=0.3, rv_min_transits=6, refit_nsig=3.0, n_shuffle=200,
          nb_radius_arcsec=2.0, nb_dG=4.0, ipd_max=10.0)

def _n(x):
    try: x = float(x)
    except Exception: return np.nan
    return x

def _ok(*xs): return all(np.isfinite(_n(x)) for x in xs)

def lum_ms(m):
    """Main-sequence luminosity (Lsun) for mass m (Msun): M^4 below 2 Msun, 1.4 M^3.5 above (textbook)."""
    m = _n(m)
    return m ** 4 if m < 2 else 1.4 * m ** 3.5

def m2_min(fM_lo, m1_lo):
    """Smallest dark companion mass allowed: solve M2^3/(M1+M2)^2 = fM_lo with the lightest star mass."""
    fM_lo, m1_lo = _n(fM_lo), _n(m1_lo)
    if not (_ok(fM_lo, m1_lo) and fM_lo > 0 and m1_lo > 0): return np.nan
    lo, hi = 1e-6, 1e4                      # x^3/(m1+x)^2 rises with x: bisection
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid ** 3 / (m1_lo + mid) ** 2 < fM_lo: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

def gates(s, thr=V1):
    """s: dict for one orbit solution + extra measurements. Returns list of (gate, status, value)."""
    P = _n(s.get('period')); out = []
    # GB0
    need = ('parallax', 'parallax_error', 'a0', 'a0_error', 'eccentricity_error', 'significance')
    if not (_ok(P, *[s.get(k) for k in need]) and P > 0 and _n(s['a0_error']) > 0 and _n(s['parallax_error']) > 0):
        out.append(('GB0 orbit quality', 'unmeasured', None))
    else:
        h = (_n(s['parallax']) / _n(s['parallax_error']) > 20000 / P and
             _n(s['a0']) / _n(s['a0_error']) > 158 / np.sqrt(P) and
             _n(s['eccentricity_error']) < 0.079 * np.log(P) - 0.244 and
             _n(s['significance']) >= thr['sig_min'])
        out.append(('GB0 orbit quality', 'pass' if h else 'fail', _n(s['significance'])))
    # GB1
    f = _n(s.get('fM_lo2s'))
    out.append(('GB1 dark mass bound > 3 Msun', 'unmeasured' if not _ok(f) else ('pass' if f > thr['fM_bh'] else 'fail'), f))
    # GB2
    e = _n(s.get('eccentricity'))
    if not _ok(e, P): out.append(('GB2 not a Gaia artefact', 'unmeasured', None))
    else:
        bad = e > thr['e_max'] or abs(P / 365.25 - 1) < thr['yr_tol']
        out.append(('GB2 not a Gaia artefact', 'fail' if bad else 'pass', e))
    # GB3
    L, m1lo = _n(s.get('lum_star')), _n(s.get('m1_lo'))
    mmin = m2_min(f, m1lo) if _ok(f) and f > 0 else np.nan
    if not _ok(L, mmin) or L <= 0: out.append(('GB3 light budget', 'unmeasured', None))
    else:
        k = thr['n_split']; hidden = k * lum_ms(mmin / k)
        out.append(('GB3 light budget', 'pass' if hidden >= thr['light_factor'] * L else 'fail', hidden / L))
    # GB4
    po, pp = _n(s.get('rv_ptp_obs')), _n(s.get('rv_ptp_pred'))
    amp, K, nt = _n(s.get('rv_amplitude_robust')), _n(s.get('K_pred')), _n(s.get('rv_nb_transits'))
    if _ok(po, pp) and pp > 0:
        r = po / pp; out.append(('GB4 speeds agree', 'pass' if r >= thr['rv_ptp_ratio'] else 'fail', r))
    elif _ok(amp, K, nt) and K > 0 and nt >= thr['rv_min_transits']:
        r = amp / (2 * K); out.append(('GB4 speeds agree', 'pass' if r >= thr['rv_amp_ratio'] else 'fail', r))
    else: out.append(('GB4 speeds agree', 'unmeasured', None))
    # GB5
    rf = s.get('refit')
    if not isinstance(rf, dict) or not _ok(rf.get('period'), rf.get('period_err'), rf.get('fM_lo2s'), rf.get('shuffle_max_dchi2'),
                                           rf.get('dchi2'), rf.get('jackknife_min_fM_lo2s'), s.get('period_error')) \
            or not _n(rf.get('n_shuffle')) >= thr['n_shuffle']:
        out.append(('GB5 own refit holds', 'unmeasured', None))
    else:
        dP = abs(_n(rf['period']) - P) / np.hypot(_n(rf['period_err']), _n(s['period_error']))
        ok = (dP <= thr['refit_nsig'] and _n(rf['fM_lo2s']) > thr['fM_bh'] and _n(rf['dchi2']) > _n(rf['shuffle_max_dchi2'])
              and _n(rf['jackknife_min_fM_lo2s']) > thr['fM_bh'])
        out.append(('GB5 own refit holds', 'pass' if ok else 'fail', dP))
    # GB6
    nb, ipd = s.get('nb_bright_within_2as'), _n(s.get('ipd_frac_multi_peak'))
    if nb not in (True, False) or not _ok(ipd):   # NaN/None/'?' = not checked
        out.append(('GB6 no blending neighbour', 'unmeasured', None))
    else: out.append(('GB6 no blending neighbour', 'fail' if (nb is True or ipd > thr['ipd_max']) else 'pass', ipd))
    return out

def tier(res):
    """Search tier from gate results (project ladder; never 'confirmed', never 'validated')."""
    st = {g: s for g, s, _ in res}
    if 'fail' in st.values(): return 'Ruled out'
    core = ['GB0 orbit quality', 'GB1 dark mass bound > 3 Msun', 'GB2 not a Gaia artefact', 'GB3 light budget', 'GB6 no blending neighbour']
    if any(st[g] != 'pass' for g in core): return 'Unconfirmed signal'
    if st['GB4 speeds agree'] != 'pass' or st['GB5 own refit holds'] != 'pass': return 'Weak candidate'
    return 'Vetted'   # highest tier this search can give; needs outside spectra to go further (docs/SHARING.md)
