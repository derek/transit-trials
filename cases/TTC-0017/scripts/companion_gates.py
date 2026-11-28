"""Two new gates used for TOI-7871.01: can the dip come from a heavy (star or brown dwarf) body
orbiting the TARGET itself? Both are fail-closed: missing or non-finite inputs give 'unmeasured'.

ellipsoidal_gate: a heavy companion tidally stretches the star; its brightness then wiggles twice per
orbit with amplitude A = alpha * (Mc/M*) * (R*/a)^3 (sin i ~ 1 for a transiting orbit; alpha ~1.2 for
an F star in the TESS band; Morris & Naftilan 1993). From a measured amplitude and error, the 3-sigma
upper limit gives an upper limit on Mc. Fails if the wiggle is detected (> 3 sigma, positive) at a level
that implies Mc > 13 Jupiter masses.

rv_gate: Gaia DR3 epoch-RV scatter (std of the epoch RVs, from radial_velocity_error) must exceed the
scatter a companion of mass Mc would cause; returns the mass excluded at 99% (Monte Carlo over 15
random phases, noise ignored, so conservative)."""
import math
import numpy as np

MJUP_MSUN = 9.546e-4


def _ok(*xs):
    try:
        return all(x is not None and math.isfinite(float(x)) for x in xs)
    except (TypeError, ValueError):
        return False


def ellipsoidal_gate(A_ppm, err_ppm, a_over_R, M_star, alpha=1.21, max_mjup=13.0):
    if not _ok(A_ppm, err_ppm, a_over_R, M_star) or err_ppm <= 0 or a_over_R <= 1 or M_star <= 0:
        return dict(outcome='unmeasured', reason='missing or invalid input')
    per_mjup = alpha * (MJUP_MSUN / M_star) * a_over_R ** -3 * 1e6        # ppm per Jupiter mass
    upper = max(A_ppm, 0.0) + 3 * err_ppm
    m_up = upper / per_mjup
    m_best = A_ppm / per_mjup
    if A_ppm > 3 * err_ppm and m_best > max_mjup:
        return dict(outcome='fail', value=float(m_best), mass_upper_mjup=float(m_up),
                    reason='ellipsoidal variation detected: companion of ~%.0f Jupiter masses' % m_best)
    if m_up > max_mjup:
        return dict(outcome='unmeasured', value=float(m_up), mass_upper_mjup=float(m_up),
                    reason='not sensitive enough to exclude a brown dwarf')
    return dict(outcome='pass', value=float(m_up), mass_upper_mjup=float(m_up),
                reason='no ellipsoidal variation; companion < %.1f Jupiter masses (3 sigma)' % m_up)


def epoch_rv_std(rv_error_kms, n_transits, floor=0.11):
    """Katz et al. 2023 (rv_method_used=1): rv_error = sqrt(pi/(2N)) * std(epoch RVs), floor 0.11 km/s."""
    if not _ok(rv_error_kms, n_transits) or n_transits < 2 or rv_error_kms <= 0:
        return None
    return math.sqrt(max(rv_error_kms ** 2 - floor ** 2, 0)) / math.sqrt(math.pi / (2 * n_transits))


def K_kms(Mc_mjup, M_star, P_days):
    Mt = M_star + Mc_mjup * MJUP_MSUN
    return 28.4329e-3 * Mc_mjup * Mt ** (-2 / 3) * (P_days / 365.25) ** (-1 / 3)


def rv_gate(rv_error_kms, n_transits, M_star, P_days, seed=3, n=20000, max_mjup=120.0):
    """Supporting test only: passes when the excluded mass is <= max_mjup (~0.12 Msun)."""
    std = epoch_rv_std(rv_error_kms, n_transits)
    if std is None or not _ok(M_star, P_days) or M_star <= 0 or P_days <= 0:
        return dict(outcome='unmeasured', reason='missing Gaia RV statistics or star mass')
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 1, (n, int(n_transits)))
    base = np.sin(2 * np.pi * ph).std(1, ddof=1)          # scatter for K = 1
    K99 = float(std / np.percentile(base, 1))              # 99% of phase draws exceed std at this K
    mj = np.arange(0.5, 3000, 0.5)
    k = np.array([K_kms(m, M_star, P_days) for m in mj])
    m_lim = float(mj[np.argmax(k > K99)]) if (k > K99).any() else float('inf')
    return dict(outcome='pass' if m_lim <= max_mjup else 'unmeasured', value=m_lim, K99_kms=K99, epoch_std_kms=std,
                reason='Gaia RV scatter excludes a companion above %.0f Jupiter masses (99%%)' % m_lim)
