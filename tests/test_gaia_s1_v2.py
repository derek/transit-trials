"""Gaia DR4 Search 1 v2 (ops/gaia_dr4_s1): the cleaning is the same for real and upside-down light curves,
a stray point no longer sets the cutoff, and a planted transit that v2 should keep is still found."""
import os
import sys

import numpy as np
import pytest

pytest.importorskip('numba')
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), 'ops', 'gaia_dr4_s1', 'lib')
sys.path.insert(0, LIB)
import clean_v2 as C  # noqa: E402
import gaiats as G  # noqa: E402


def fake_star(seed=0, n=80, err=0.01):
    rs = np.random.default_rng(seed)
    t = np.sort(rs.uniform(0, 1800, n)); f = 1.0 + rs.normal(0, err, n); e = np.full(n, err)
    return t, f, e


def test_real_and_upside_down_keep_exactly_the_same_points():
    t, f, e = fake_star(1)
    f[10] = 40.0; f[20] = 0.0001            # one stray bright point, one stray faint point
    a = C.prepare_v2(t, f, e, invert=False); b = C.prepare_v2(t, f, e, invert=True)
    assert np.array_equal(a[0], b[0]) and np.allclose(a[1], -b[1])
    assert a[4] >= 2                      # both strays were clipped


def test_go_red_v1_kept_a_stray_point_that_made_a_huge_fake_dip_upside_down():
    t, f, e = fake_star(2)
    f[30] = 40.0                          # bright stray point: v1 drops it only in the real copy
    ty, yy, sy, _ = G.prepare(t, f, e, invert=True)
    assert np.max(-yy / sy) > 20   # upside-down it is a >20 sigma "dip" kept by v1
    t2, y2, s2, _, ncl = C.prepare_v2(t, f, e, invert=True)
    assert np.max(-y2 / s2) < 5 and ncl >= 1


def test_planted_transit_survives_v2_cleaning_and_is_found():
    rs = np.random.default_rng(3)
    n = 400; t = np.sort(rs.uniform(0, 1800, n)); e = np.full(n, 0.01)
    P, T0, dur = 3.1, 1.0, 0.1
    f = C.inject_box(t, 1.0 + rs.normal(0, 0.01, n), P, T0, dur, 0.06)
    tt, y, s, _, _ = C.prepare_v2(t, f, e)
    b = G.search(tt, y, s, 1.4)
    assert C.harmonic_hit(b['P'], P) and b['n_in'] >= 4
    # the cost of a tighter clip, on purpose: at 5 sigma the dip points themselves (6 sigma) would be thrown away
    assert C.prepare_v2(t, f, e, clip=5.0)[4] > C.prepare_v2(t, f, e)[4]


def test_harmonics_and_injection_box():
    assert C.harmonic_hit(6.2, 3.1) and C.harmonic_hit(1.55, 3.1) and not C.harmonic_hit(4.0, 3.1)
    t = np.array([0.0, 0.01, 1.5, 3.1]); f = np.ones(4)
    out = C.inject_box(t, f, 3.1, 0.0, 0.05, 0.1)
    assert np.allclose(out, [0.9, 0.9, 1.0, 0.9])
