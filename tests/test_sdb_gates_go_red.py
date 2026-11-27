"""Hot-subdwarf search gates (searches/hot-subdwarfs-2026-11-27/scripts/sdgates.py): go-red and fail-closed.
Every gate must reject an input built to fail it, and never pass empty or NaN input."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'searches', 'hot-subdwarfs-2026-11-27', 'scripts'))
import sdgates as g
NAN = float('nan')

def test_sde():
    assert g.g_sde(2000, 1354.10)[0] == 'pass'; assert g.g_sde(1000, 1354.10)[0] == 'fail'
    for bad in (None, NAN, 'x'): assert g.g_sde(bad, 1354.10)[0] == 'unmeasured'

def test_dipbump():
    assert g.g_dipbump(100, 10, 3)[0] == 'pass'; assert g.g_dipbump(100, 50, 3)[0] == 'fail'
    for a, b in ((None, 1), (1, None), (1, 0), (NAN, 1)): assert g.g_dipbump(a, b, 3)[0] == 'unmeasured'

def test_width():
    # HW Vir: 0.1167 d, ~14-min eclipse box -> allowed
    assert g.g_width(14.4, 0.1167)[0] == 'pass'
    assert g.g_width(2.0, 1.0)[0] == 'fail'            # shorter than any body crossing a 0.2 Rsun star at 1 d
    assert g.g_width(120, 1.0)[0] == 'fail'            # longer than a red-dwarf eclipse at 1 d
    assert g.g_width(20, 0.05)[0] == 'fail'            # more than 25% of a 0.05-d period
    for w, p in ((NAN, 1), (10, None), (10, 0)): assert g.g_width(w, p)[0] == 'unmeasured'

def test_sector_dominance():
    assert g.g_sector_dominance(json.dumps({'1': 5, '2': 5, '3': 4}))[0] == 'pass'
    assert g.g_sector_dominance(json.dumps({'1': 9, '2': 0.5}))[0] == 'fail'
    assert g.g_sector_dominance(json.dumps({'1': 9}))[0] == 'unmeasured'
    assert g.g_sector_dominance('not json')[0] == 'unmeasured'
    assert g.g_sector_dominance(json.dumps({'1': 'nan', '2': 9}))[0] == 'unmeasured'
    assert g.g_sector_dominance(json.dumps({'1': 0, '2': -1}))[0] == 'unmeasured'

def test_known():
    assert g.g_known(0.0657, [0.1315312])[0] == 'fail'      # half of the VSX period (GALEX J14019-7513)
    assert g.g_known(0.4, [0.1315312])[0] == 'pass'
    assert g.g_known(0.4, None)[0] == 'unmeasured'           # failed look-up is not "no match"

def test_first_fail_closed():
    assert g.first_fail([('a', ('pass', 1)), ('b', ('unmeasured', None))])[0] == 'b'
    assert g.first_fail([('a', ('pass', 1))]) is None

def test_mutation_canary():
    """switch the width gate off (always pass): the too-long box above must then slip through"""
    orig = g.g_width
    try:
        g.g_width = lambda w, p: ('pass', w)
        assert g.g_width(120, 1.0)[0] == 'pass'
    finally:
        g.g_width = orig
    assert g.g_width(120, 1.0)[0] == 'fail'
