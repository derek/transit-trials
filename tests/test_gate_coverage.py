"""tools/gate_coverage.py: the per-gate report and the "which stars flipped" list (audit gap 2, 6 Dec 2026).

The report must agree with the scorecard's own totals (otherwise it describes some other count), must list a flip
in both directions, and must count a gate as deciding a row only when it is the row's only failing gate."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))

import gate_coverage as gc  # noqa: E402
import scorecard as sc  # noqa: E402


def test_flips_both_ways_and_only_changes():
    base = [('small_planet', 'A', {'G1_oot': 'fail'}, False), ('small_fp', 'B', {'G1_oot': 'fail'}, False),
            ('toi', 'C', {}, True)]
    new = [('small_planet', 'A', {'G1_oot': 'pass'}, True), ('small_fp', 'B', {'G1_oot': 'pass'}, True),
           ('toi', 'C', {}, True)]
    fl = gc.flips(base, new)
    assert [(s, i, b, a) for s, i, b, a, _ in fl] == [('small_planet', 'A', False, True), ('small_fp', 'B', False, True)]
    assert all(ch == ['G1_oot'] for *_, ch in fl)
    assert gc._word('small_planet', True) == 'kept' and gc._word('small_fp', True) == 'let through'
    assert gc.flips(new, new) == []


def test_decides_only_when_the_only_fail():
    rows = [('null', 'x', {'G1_oot': 'fail', 'G1_sec': 'fail'}, False), ('null', 'y', {'G1_oot': 'fail'}, False),
            ('null', 'z', {'G1_oot': 'unmeasured'}, False)]
    cov, n = gc.coverage(rows)
    assert cov['G1_oot']['null'] == dict(fail=2, unmeasured=1, decides=1)
    assert cov['G1_sec']['null'] == dict(fail=1, unmeasured=0, decides=0)
    assert n['null'] == 3


def test_idle_gate_is_named():
    cov, n = gc.coverage([('null', 'x', {'G1_oot': 'fail', 'G1_depth': 'pass'}, False)])
    text = gc.markdown(cov, n, ['G1_oot', 'G1_depth'])
    assert 'Not exercised' in text and '`G1_depth`.' in text.split('Not exercised')[1]


def test_fast_totals_match_the_scorecard():
    """The report's kept/caught counts are the scorecard's own fast-tier numbers for the same gate version."""
    cal = sc.current_periodic_cal()
    rows = gc.fast_rows(cal)
    kept = lambda s: sum(1 for r in rows if r[0] == s and r[3])
    assert kept('toi') == sc.replay_tois(cal)
    assert kept('null') == sc.replay_null(cal)
    assert kept('pooled_null') == sc.replay_pooled_null(cal)[0]
    key = sc.small_answer_key(cal)
    if key:
        assert kept('small_planet') == key['kept']
        assert sum(1 for r in rows if r[0] == 'small_fp') - kept('small_fp') == key['caught']


def test_deep_rows_new_and_old_format(tmp_path):
    """A saved deep scorecard: new runs carry every non-passing gate; old runs only the first gate's label."""
    toi = sc._tois()[0]
    label = next(g['label'] for g in sc.current_periodic_cal()['gates'] if g['id'] == 'G1_oot')
    sig_new = dict(P=toi['P'], ok=False, verdict=label, dup_of=None, nonpass={'G1_oot': 'fail', 'G1_sec': 'fail'})
    sig_old = dict(P=toi['P'], ok=False, verdict=label, dup_of=None)
    for sig, want in ((sig_new, {'G1_oot': 'fail', 'G1_sec': 'fail'}), (sig_old, {'G1_oot': 'fail'})):
        p = tmp_path / 'sc.json'
        p.write_text(json.dumps(dict(info=dict(deep=dict(tois=[dict(toi=toi['toi'], tic=toi['tic'], signals=[sig])],
                                                          null=[dict(tic=1, signals=[dict(P=2.0, ok=True, verdict='PASS',
                                                                                          dup_of=None)])])))))
        rows = gc.deep_rows(str(p))
        assert ('tois', f"TOI-{toi['toi']}", want, False) in rows
        assert ('null', 'TIC 1 P=2.00000', {}, True) in rows           # an upside-down signal let through
