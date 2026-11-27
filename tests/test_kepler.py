"""Kepler/K2 second look (tools/transit/kepler.py, calibration/kepler_v1.yaml). Offline: fake light curves.

Every check must go red once on purpose (AGENTS.md), anything missing must be 'not measured' (never a pass), and
because v1 is information only no check may change a verdict.
"""
import os, sys

import numpy as np
import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from transit import kepler, pipeline  # noqa: E402
from transit.outcome import Check, PASS  # noqa: E402

P, T0, DUR, DEPTH = 3.5, 1500.2, 0.12, 0.002


class LC(dict):
    meta = {'products': [{'mission': 'Kepler'}]}


def fake(depth=DEPTH, secondary=0.0, odd_extra=0.0, sd=3e-4, seed=1, P_true=P * 1.0003):
    rng = np.random.default_rng(seed)
    t = np.arange(-1500.0, -1100.0, 0.0204)               # BTJD: Kepler years, long cadence
    f = 1 + rng.normal(0, sd, len(t))
    ph = (t - T0) / P_true
    cyc = np.round(ph)
    intr = np.abs((ph - cyc) * P_true) < DUR / 2
    f[intr] -= depth + odd_extra * (cyc[intr] % 2)
    sec = np.abs(((ph - 0.5) - np.round(ph - 0.5)) * P_true) < DUR / 2
    f[sec] -= secondary
    d = LC(time=t, flux=f, flux_err=np.full(len(t), sd), quality=np.zeros(len(t), int),
           segment=(np.arange(len(t)) // 4000).astype(np.int16))
    return lambda tic: d


def by_test(cs):
    return {c.test: c for c in cs}


def run(lc_fn, **k):
    return by_test(kepler.run(1, P=k.get('P', P), t0=T0, dur=DUR, depth=k.get('depth', DEPTH), lc_fn=lc_fn))


def test_on_target_planet_nothing_flagged():
    out = run(fake())
    assert all(c.outcome == 'info' for c in out.values())
    assert [out[t].extra['flag'] for t in kepler.TESTS] == [False, False, False], {k: c.reason for k, c in out.items()}
    assert 0.8 < out['kepler.transit'].value < 1.2           # same depth; the slightly drifted period is found


def test_shallow_in_kepler_goes_red():
    c = run(fake(depth=DEPTH * 0.3))['kepler.transit']
    assert c.extra['flag'] is True and 'neighbour' in c.reason


def test_missing_dip_goes_red():
    c = run(fake(depth=0.0))['kepler.transit']
    assert c.extra['flag'] is True and 'no clear dip' in c.reason


def test_secondary_goes_red():
    assert run(fake(secondary=8e-4))['kepler.secondary'].extra['flag'] is True


def test_odd_even_goes_red():
    assert run(fake(odd_extra=1.5e-3))['kepler.odd_even'].extra['flag'] is True


def test_not_watched_and_errors_are_not_measured():
    for fn in (lambda tic: None, lambda tic: (_ for _ in ()).throw(RuntimeError('MAST down'))):
        out = run(fn)
        assert all(c.extra['flag'] is None and c.outcome == 'info' for c in out.values())
    out = by_test(kepler.run(1, P=None, t0=T0, dur=DUR, depth=DEPTH, lc_fn=fake()))
    assert all(c.extra['flag'] is None for c in out.values())


def test_flags_never_change_the_verdict():
    cal = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), '..', 'calibration', 'deep_tests_v4.yaml')))
    base = [Check(t, PASS, 1.0, '', '') for t in cal['kill_tests']]
    flagged = kepler.run(1, P=P, t0=T0, dur=DUR, depth=DEPTH, lc_fn=fake(depth=0.0, secondary=8e-4))
    assert pipeline.overall(base + flagged, cal)[0] == 'pass'
