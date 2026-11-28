"""Noise test for a signal predicted in advance (tools/transit/prereg.py, calibration/prereg_null_v1.yaml).

Offline, fake light curves. Every outcome must go red once on purpose, missing input must be 'not measured', and
the real and upside-down copies must be scanned over the same boxes.
"""
import os, sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import prereg  # noqa: E402
from transit.outcome import PASS, FAIL, UNMEASURED  # noqa: E402

P, T0, DUR = 3.18, 4300.1, 0.075
REC = 'doi:10.5281/zenodo.0000000'


def fake(depth=0.0, sd=4e-4, seed=3, t_start=4345.0, t_end=4371.0, cad=200 / 86400, spike_phase=None, spike=0.0):
    rng = np.random.default_rng(seed)
    t = np.arange(t_start, t_end, cad)
    f = 1 + rng.normal(0, sd, len(t))
    ph = (((t - T0) / P) + 0.5) % 1 - 0.5
    f[np.abs(ph * P) < DUR / 2] -= depth
    if spike_phase is not None:
        php = (((t - T0) / P - spike_phase) + 0.5) % 1 - 0.5
        f[np.abs(php * P) < DUR / 2] -= spike
    return t, f


def test_strong_predicted_dip_passes():
    t, f = fake(depth=6e-4)
    c = prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=REC)
    assert c.outcome == PASS, c.reason
    assert c.extra['n_null'] >= 40


def test_no_dip_fails():
    t, f = fake(depth=0.0)
    c = prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=REC)
    assert c.outcome == FAIL, c.reason


def test_bigger_dip_elsewhere_fails():
    # a stronger dip at another phase of the same period: the predicted one is not special
    t, f = fake(depth=4e-4, spike_phase=0.4, spike=9e-4)
    c = prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=REC)
    assert c.outcome == FAIL, c.reason


def test_flare_like_bump_counts_in_flipped_copy():
    # an upward bump at another phase becomes a dip once flipped and must raise the bar
    t, f = fake(depth=4e-4, spike_phase=0.3, spike=-9e-4)
    c = prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=REC)
    assert c.outcome == FAIL
    assert c.extra['null_max_flipped'] > c.extra['null_max_real']


def test_data_before_prediction_are_ignored():
    # strong dips only in data taken before the prediction: nothing left to test
    t, f = fake(depth=6e-4, t_start=4300.0, t_end=4330.0)
    c = prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=REC)
    assert c.outcome == UNMEASURED


def test_no_public_record_is_not_measured():
    t, f = fake(depth=6e-4)
    assert prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=None).outcome == UNMEASURED


def test_empty_and_nan_are_not_measured():
    assert prereg.run([], [], P, T0, DUR, 4340.0, record=REC).outcome == UNMEASURED
    t, f = fake(depth=6e-4)
    assert prereg.run(t, f * np.nan, P, T0, DUR, 4340.0, record=REC).outcome == UNMEASURED
    assert prereg.run(t, f, P, T0, DUR, float('nan'), record=REC).outcome == UNMEASURED


def test_one_dip_is_not_measured():
    t, f = fake(depth=6e-4, t_start=4345.0, t_end=4347.5)
    c = prereg.run(t, f, P, T0, DUR, predicted_before=4340.0, record=REC)
    assert c.outcome == UNMEASURED


def test_calibration_is_frozen_and_flagged():
    cal = prereg.load()
    assert cal['motivated_by'].startswith('TIC 4206066')
    assert cal['cutoffs']['min_null_draws'] >= 40
