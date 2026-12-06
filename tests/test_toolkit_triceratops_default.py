"""TRICERATOPS runs by default on every candidate not already ruled out (PROCESS_GUIDE step 7).

deep_periodic(run_triceratops='survivors') is the default: a signal whose star, fit, pixel and LEO-Vetter
tests did not fail gets TRICERATOPS; one that a kill test already ruled out does not (it would cost
5-40 minutes for nothing). The expensive steps are replaced by stubs, so this runs in well under a second.
Go-red: the 'ruled out' case must skip TRICERATOPS, and an unmeasured kill test must not count as ruled out.
"""
import os
import numpy as np
import pytest
import yaml

from transit import pipeline, star, fit, pixels, vetters
from transit.outcome import Check, PASS, FAIL, UNMEASURED, INFO

CAL = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), '..', 'calibration', 'deep_tests_v2.yaml')))
V = dict(P=3.0, t0=2000.3, dur_h=2.4, depth=0.002)


def _stub(monkeypatch, leo_outcome=PASS, host_outcome=PASS):
    calls = []
    t = np.linspace(2000, 2027, 2000)
    L = dict(t=t, f=np.ones_like(t), s=np.where(t < 2013.5, 40, 41))
    monkeypatch.setattr(pipeline.periodic, 'prep', lambda L, star=None: (L['t'], L['f'], 1e-3, None))
    monkeypatch.setattr(star, 'measure', lambda st, **kw: {'rho': 1.0})
    monkeypatch.setattr(star, 'density_check', lambda fr, sm, cal: Check('stellar.density_match', PASS, 1.0))
    monkeypatch.setattr(fit, 'fit_periodic', lambda *a, **k: {'k': 0.04})
    monkeypatch.setattr(fit, 'shape_test', lambda fr: {})
    monkeypatch.setattr(fit, 'shape_check', lambda sh, cal: Check('shape.radius_ratio', PASS, 20))
    monkeypatch.setattr(pixels, 'run', lambda *a, **k: (Check('pixel.host', host_outcome, 0),
                                                         Check('pixel.centroid', INFO, 0), None))
    monkeypatch.setattr(vetters, 'leo', lambda *a, **k: Check('vet.leo', leo_outcome, None))
    monkeypatch.setattr(pipeline, '_kepler', lambda *a, **k: [])      # no archive call (Kepler/K2 look-up)

    def tri(*a, **k):
        calls.append(k)
        return Check('fpp.triceratops', INFO, 0.2, '', 'stub')
    monkeypatch.setattr(vetters, 'triceratops', tri)
    return L, calls


def _names(checks):
    return [c.test for c in checks]


def test_survivor_gets_triceratops_by_default(monkeypatch):
    L, calls = _stub(monkeypatch)
    checks, det = pipeline.deep_periodic(1, V, CAL, L=L, st={})
    assert 'fpp.triceratops' in _names(checks) and len(calls) == 1
    assert calls[0]['validate_below'] == CAL['triceratops']['validate_below']
    assert 'triceratops_skipped' not in det


@pytest.mark.parametrize('which', ['leo', 'pixels'])
def test_ruled_out_candidate_skips_triceratops(monkeypatch, which):
    L, calls = _stub(monkeypatch, leo_outcome=FAIL if which == 'leo' else PASS,
                     host_outcome=FAIL if which == 'pixels' else PASS)
    checks, det = pipeline.deep_periodic(1, V, CAL, L=L, st={})
    assert 'fpp.triceratops' not in _names(checks) and calls == []
    assert det['triceratops_skipped'].startswith('already ruled out')
    assert pipeline.overall(checks, CAL)[0] == 'fail'


def test_unmeasured_is_not_ruled_out(monkeypatch):
    """An unmeasured kill test leaves the candidate open, so it still gets TRICERATOPS."""
    L, calls = _stub(monkeypatch, leo_outcome=UNMEASURED)
    checks, _ = pipeline.deep_periodic(1, V, CAL, L=L, st={})
    assert len(calls) == 1
    assert pipeline.overall(checks, CAL)[0] == 'unmeasured'   # TRICERATOPS never turns it into a pass


def test_explicit_switches_still_work(monkeypatch):
    L, calls = _stub(monkeypatch, leo_outcome=FAIL)
    pipeline.deep_periodic(1, V, CAL, run_triceratops=True, L=L, st={})
    assert len(calls) == 1
    L, calls = _stub(monkeypatch)
    pipeline.deep_periodic(1, V, CAL, run_triceratops=False, L=L, st={})
    assert calls == []
    with pytest.raises(ValueError):
        pipeline.deep_periodic(1, V, CAL, run_triceratops='yes', L=L, st={})
