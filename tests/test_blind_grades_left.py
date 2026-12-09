"""The "sealed grades left" table counts folders only and fails closed (tools/blind_grades_left.py)."""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import blind_budget as bb
import blind_grades_left as gl

SETS = {'D': ('FBS-D', ('single', 'multi'), 'open'), 'A': ('FBS-A', None, 'spent')}


def _grade(root, name, groups, mode):
    d = root / 'FBS-D' / 'graded' / name
    d.mkdir(parents=True)
    (d / 'totals.json').write_text(json.dumps(dict(groups=groups, mode=mode)))


def test_counts_left_per_group_and_mode_and_retirement(tmp_path):
    (tmp_path / 'FBS-A').mkdir()
    _grade(tmp_path, 'r1-single-search', 'single', 'search')
    _grade(tmp_path, 'r2-single-search', 'single', 'search')
    bb.retire(str(tmp_path / 'FBS-D'), 'multi-given', 'opened')
    got = {(r['set'], r['slot']): r['left'] for r in gl.rows(str(tmp_path), SETS)}
    assert got[('D', 'single-search')] == bb.BUDGET - 2
    assert got[('D', 'single-given')] == bb.BUDGET
    assert got[('D', 'multi-given')] == 0                       # retired is never "plenty left"
    assert got[('A', None)] == 0                                # a spent set has nothing left


def test_unreadable_set_is_unknown_not_plenty(tmp_path):
    rs = gl.rows(str(tmp_path), SETS)                           # no set folders at all
    assert all(r['left'] is None for r in rs if r['set'] == 'D')
    assert 'unknown' in gl.table(rs)
