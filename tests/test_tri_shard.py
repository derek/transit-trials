"""tools/tri_shard.py: splitting TRICERATOPS repeats over machines and putting the answers back together."""
import copy
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from tools import tri_shard as ts

CAL = {'triceratops': {'n_runs': 20, 'drop_pixel_excluded': {'raw_runs': 5}}}


def part(runs, outcome='info', raw=()):
    return {'checks': [{'test': 'fpp.triceratops', 'outcome': outcome, 'reason': 'x',
                        'extra': {'runs': runs, 'pixel_exclusion': {'raw_runs': list(raw)}}}]}


def test_env_parse():
    assert ts.parts_from_env({}) is None
    assert ts.parts_from_env({'TRI_SHARD': '2/4'}) == (2, 4)
    with pytest.raises(ValueError):
        ts.parts_from_env({'TRI_SHARD': '4/4'})


def test_shares_cover_every_repeat():
    c = copy.deepcopy(CAL)
    assert ts.apply(c, {'TRI_SHARD': '0/4'}) == (0, 4)
    assert c['triceratops']['n_runs'] == 5 and c['triceratops']['drop_pixel_excluded']['raw_runs'] == 2
    c = copy.deepcopy(CAL)
    ts.apply(c, {'TRI_SHARD': '1/3'})
    assert 3 * c['triceratops']['n_runs'] >= 20          # never fewer repeats than the config asks for
    c = copy.deepcopy(CAL)
    assert ts.apply(c, {}) is None and c == CAL           # not split: untouched


def test_combine_matches_one_machine():
    runs = [(0.02 + 0.001 * k, 1e-4) for k in range(20)]
    one = ts.combine([part(runs)])
    four = ts.combine([part(runs[i::4]) for i in range(4)])
    assert four['measured'] and four['n_runs'] == 20
    assert four['FPP'] == pytest.approx(one['FPP']) and four['FPP_range'] == one['FPP_range']
    assert 'assumes the dip is real and a typical target' in four['why']
    assert not four['reaches_strong_candidate_bar']       # FPP above 1.5%


def test_a_part_not_measured_is_never_a_pass():
    good = part([(0.001, 1e-5)] * 5, outcome='pass')
    bad = part([], outcome='unmeasured')
    r = ts.combine([good, good, good, bad])
    assert r['measured'] is False and 'part 3' in r['why']
    assert ts.combine([])['measured'] is False
    assert ts.combine([{'checks': []}])['measured'] is False


def test_strong_candidate_bar():
    runs = [(0.005, 1e-4)] * 5
    assert ts.combine([part(runs, 'pass')] * 4)['reaches_strong_candidate_bar'] is True
    assert ts.combine([part([(0.005, 0.01)] * 5)] * 4)['reaches_strong_candidate_bar'] is False


def test_a_lost_machine_is_flagged_and_never_a_pass():
    good = part([(0.001, 1e-5)] * 5, outcome='pass')
    r = ts.combine([good] * 3, expect=4)
    assert r['measured'] and r['complete'] is False and r['n_runs'] == 15
    assert r['reaches_strong_candidate_bar'] is False and r['why'].startswith('PARTIAL, 3 of 4')
    assert ts.combine([good] * 4, expect=4)['complete'] is True
