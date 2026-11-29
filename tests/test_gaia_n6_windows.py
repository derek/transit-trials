"""Gaia DR4 snapshot windows for test N6 (docs/gaia_dr4_n6_windows/windows.py): the in-dip rule fails closed.

A snapshot may only count as "in the dip" when it is inside the dip for every timing the errors allow. When the
allowed range is as wide as the dip, the snapshot is "window_too_wide" (unmeasured), never "in_dip".
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'docs', 'gaia_dr4_n6_windows'))
import windows as w  # noqa: E402

T14 = 3 / 24.  # a 3-hour dip


def test_centre_with_tight_timing_is_in_dip():
    assert w.classify(0.0, 5 / 1440., T14) == w.STATUS_IN


def test_window_wider_than_dip_is_unmeasured_not_in_dip():
    # go-red: mid-dip by the nominal schedule, but the timing could be off by 2 hours either way
    assert w.classify(0.0, 2 / 24., T14) == w.STATUS_WIDE
    assert w.classify(0.0, T14 / 2, T14) == w.STATUS_WIDE  # exactly as wide as half the dip: still unmeasured


def test_near_the_edge_is_unsure():
    # 1.4 h from mid-dip of a 3 h dip with 10 min timing slack: could be inside or outside
    assert w.classify(1.4 / 24, 10 / 1440., T14) == w.STATUS_EDGE


def test_far_away_is_out_of_dip_even_with_wide_window():
    assert w.classify(1.0, 2 / 24., T14) == w.STATUS_OUT


def test_timing_error_grows_with_epochs():
    eph = dict(P=10.0, T0=2000.0, sig_P=1e-4, sig_T0=1e-3, cov_T0_P=0.0)
    _, _, s_near = w.predict(eph, 2000.0)
    _, _, s_far = w.predict(eph, 2000.0 - 200 * 10.0)
    assert np.isclose(s_near, 1e-3)
    assert np.isclose(s_far, np.hypot(1e-3, 200 * 1e-4))


def test_tcb_to_tdb_offset():
    # TCB runs ahead of TDB by about 18.6 s around 2016 (IAU 2006 B3)
    jd = 2457400.0
    d_s = (jd - w.tcb_to_tdb(jd)) * 86400
    assert 18.0 < d_s < 19.5


def test_trapezoid_depth_profile():
    d = w.trapezoid(np.array([0.0, T14 / 2 * 0.95, T14]), 0.01, T14, 0.2)
    assert d[0] == 0.01 and 0 < d[1] < 0.01 and d[2] == 0.0
