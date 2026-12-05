"""Deep-tier false-positive line (tools/deep_fp_line.py): how a star is sorted, and that unmeasured is never a pass."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import deep_fp_line as d
from transit.outcome import Check

DCAL = dict(kill_tests=['pixel.host', 'stellar.density_match', 'shape.radius_ratio', 'vet.leo'])


def _checks(**o):
    base = dict(zip(DCAL['kill_tests'], ['pass'] * 4)); base['fpp.triceratops'] = 'pass'; base.update(o)
    return [Check(t, v) for t, v in base.items()]


def test_a_failed_kill_test_is_caught():
    assert d.classify(_checks(**{'vet.leo': 'fail'}), DCAL)[0] == 'caught'


def test_an_unmeasured_kill_test_is_not_caught_and_not_a_pass():
    assert d.classify(_checks(**{'pixel.host': 'unmeasured'}), DCAL)[0] == 'unmeasured'


def test_a_missing_test_is_unmeasured():                                 # go-red: a test that never ran can't count
    assert d.classify(_checks()[:2], DCAL)[0] == 'unmeasured'


def test_triceratops_not_run_or_unmeasured_is_unmeasured():
    assert d.classify(_checks(**{'fpp.triceratops': 'unmeasured'}), DCAL)[0] == 'unmeasured'
    assert d.classify([c for c in _checks() if c.test != 'fpp.triceratops'], DCAL)[0] == 'unmeasured'


def test_only_all_clear_is_let_through():
    assert d.classify(_checks(), DCAL)[0] == 'let_through_validated'
    assert d.classify(_checks(**{'fpp.triceratops': 'fail'}), DCAL)[0] == 'let_through_unvalidated'


def test_scope_is_the_development_half_only():
    import scorecard as sc
    if not os.path.exists(sc.SMALL_KEY):
        return
    assert all(sc.dev_half(r['tic']) and r['group'] == 'fp' and not r.get('alias_jump') for r in d.in_scope())
