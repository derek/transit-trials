"""W6 of Searches 5-6 (giant planets / brown dwarfs by wobble): our own from-scratch refit of DR4 epoch astrometry.
Written 2026-11-30, before DR4. It calls the frozen black-hole refit (bh_gb5.refit, Search 4) UNCHANGED, so both
searches use one fitter, and adds only the companion mass from the refit's fM and the host mass.
Output dict = what wobble_gates.gates() reads as s['refit'].
Self-test: test_wobble_refit.py (planted planet-sized orbit must pass; the same star with no orbit and a copy with
time stamps shuffled must fail)."""
import numpy as np
import bh_gb5 as G5                       # frozen (blackholes/HASHES.txt); imported, never edited
import wobble_gates as W


def refit(d, m1, n_shuffle=200, n_starts=20, seed=20261202, processes=4):
    """d: along-scan points (bh_gb5.transits_from_epoch_astrometry). m1: host mass (Msun) used for the mass."""
    r = G5.refit(d, n_shuffle=n_shuffle, n_starts=n_starts, seed=seed, jackknife=True, processes=processes)
    fM = r.get('fM', np.nan)
    r['m2_med_mj'] = float(W.solve_m2(np.array([fM]), m1)[0] * W.MJ_PER_MSUN) if np.isfinite(fM) and fM > 0 else np.nan
    return r
