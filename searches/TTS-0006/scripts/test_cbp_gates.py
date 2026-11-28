"""Go-red and fail-closed tests for the circumbinary hunt's gates (run: pytest test_cbp_gates.py)."""
import numpy as np, pandas as pd, pytest
import cbp_gates as G
import multi as M
import apply_gates as A

NAN = float('nan')


# ---- every gate goes red on an input built to fail it ----
def test_near_gap_red():   assert G.g_near_gap(0.1)[0] == 'fail'
def test_common_red():     assert G.g_common([6.0] * 5 + [0.0] * 50)[0] == 'fail'
def test_binphase_red():   assert G.g_binphase(0.002, 0.0002, 0.003)[0] == 'fail'
def test_sap_red_low():    assert G.g_sap(0.0001, 0.002)[0] == 'fail'
def test_sap_red_high():   assert G.g_sap(0.01, 0.002)[0] == 'fail'
def test_bkg_red():        assert G.g_bkg(-8.0)[0] == 'fail'
def test_centroid_red():   assert G.g_centroid(9.0)[0] == 'fail'
def test_ses_red():        assert G.g_ses(10.0, 16.0)[0] == 'fail'


# ---- and green on a clean input ----
def test_greens():
    assert G.g_near_gap(1.0)[0] == 'pass'
    assert G.g_common([0.5] * 60)[0] == 'pass'
    assert G.g_binphase(0.0001, 0.0002, 0.003)[0] == 'pass'
    assert G.g_sap(0.002, 0.002)[0] == 'pass'
    assert G.g_bkg(1.0)[0] == 'pass' and G.g_centroid(1.0)[0] == 'pass'
    assert G.g_ses(20.0, 16.0)[0] == 'pass'


# ---- fail-closed: missing / NaN / too-little input is never a pass ----
@pytest.mark.parametrize('call', [
    lambda: G.g_near_gap(NAN), lambda: G.g_common([NAN] * 50), lambda: G.g_common([1.0] * 5),
    lambda: G.g_binphase(NAN, 0.1, 0.1), lambda: G.g_binphase(0.1, 0.0, 0.1),
    lambda: G.g_sap(NAN, 0.002), lambda: G.g_sap(0.002, 0.0), lambda: G.g_bkg(NAN),
    lambda: G.g_centroid(NAN), lambda: G.g_ses(NAN, 16.0), lambda: G.g_ses(20.0, NAN)])
def test_fail_closed(call):
    assert call()[0] == 'unmeasured'


def test_overall():
    assert G.overall(['pass', 'pass']) == 'pass'
    assert G.overall(['pass', 'unmeasured']) == 'unmeasured'
    assert G.overall(['unmeasured', 'fail']) == 'fail'


# ---- star-level gates ----
def _events(tcs, depth=0.004, ses=10.0, h=6):
    return pd.DataFrame(dict(tic=1, tc=tcs, depth=depth, ses=ses, h=h, pre_ses='pass'))


def test_periodic_red():
    """6 equal dips on a strict 23.4 d period: an eclipse train, must fail E9."""
    E = M.gate_stars(_events(1500 + 23.4 * np.array([0, 3, 7, 12, 30, 41])))
    assert (E.E9_periodic == 'fail').all() and not E.gated.any()


def test_periodic_green_ttv():
    """circumbinary-like times (period ~95 d, wandering by ~1-3 d) must NOT be called periodic."""
    t = np.array([1579.04, 2049.96, 3085.38, 3744.46, 3836.96, 4025.63])   # TOI-1338 b events here
    E = M.gate_stars(_events(t))
    assert (E.E9_periodic == 'pass').all()


def test_depth_red():
    E = M.gate_stars(_events([1500.0, 1600.0], depth=0.08))
    assert (E.E8_depth == 'fail').all() and not E.gated.any()


def test_multi_needs_consistent_depths():
    E = M.gate_stars(pd.concat([_events([1500.0], depth=0.001), _events([1600.0], depth=0.01)]))
    assert M.multi_stat(E, 2)[0] == 0.0
    E = M.gate_stars(_events([1500.0, 1600.0]))
    assert M.multi_stat(E, 2)[0] == pytest.approx(np.sqrt(200))


def test_multi_needs_separation():
    E = M.gate_stars(_events([1500.0, 1502.0]))
    assert M.multi_stat(E, 2)[0] == 0.0


# ---- the binary-phase fold catches an eclipse leftover that drifts in time ----
def test_fold_catches_drifting_leftover():
    P = 34.5; t = np.arange(1300, 2300, 1 / 48.)
    r = np.random.default_rng(1).normal(0, 3e-4, len(t))
    drift = 0.0004 * (t - 1300)                                   # 0.4 d over 1000 d
    ph = ((t - 1300.3 - drift) / P + 0.5) % 1 - 0.5
    r[np.abs(ph * P) < 0.08] -= 0.015
    B = pd.DataFrame(dict(t=t, r=r))
    tc = 1300.3 + 20 * P + 0.0004 * (20 * P)
    full = G.g_binphase(*A.fold_check(B, tc, 4, P)[:2], 0.015)
    local = G.g_binphase(*A.fold_check(B, tc, 4, P, maxcyc=5)[:2], 0.015)
    assert local[0] == 'fail'
    assert full[0] in ('pass', 'fail')      # the all-cycle fold may miss it: that is why E3 uses both


def test_binary_train_red():
    """dips every binary period with a slow drift (as in TIC 55652896) must fail E9b."""
    M.PBIN[1] = 34.5
    tc = 1600 + 34.5 * np.array([0, 5, 21, 22, 40, 61]) + 0.0003 * 34.5 * np.array([0, 5, 21, 22, 40, 61])
    E = M.gate_stars(_events(tc))
    assert (E.E9b_binary_train == 'fail').all()


def test_binary_train_green_toi1338():
    M.PBIN[1] = 14.60856
    E = M.gate_stars(_events(np.array([1579.04, 2049.96, 3085.38, 3744.46, 3836.96, 4025.63])))
    assert (E.E9b_binary_train == 'pass').all()
