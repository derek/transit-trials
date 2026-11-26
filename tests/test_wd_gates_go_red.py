"""White-dwarf search gates (searches/white-dwarfs-2026-11-26/scripts/wdgates.py): go-red and fail-closed."""
"""Go-red tests: every gate must reject an input built to fail it, and never pass empty input."""
import sys, math, json; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))), 'searches', 'white-dwarfs-2026-11-26', 'scripts'))
import wdgates as g
NAN = float('nan')
def test_sde():
    assert g.g_sde(30, 20)[0] == 'pass'; assert g.g_sde(10, 20)[0] == 'fail'
    for bad in (None, NAN, 'x'): assert g.g_sde(bad, 20)[0] == 'unmeasured'
def test_dipbump():
    assert g.g_dipbump(100, 10, 3)[0] == 'pass'; assert g.g_dipbump(100, 50, 3)[0] == 'fail'
    for a, b in ((None, 1), (1, None), (1, 0), (NAN, 1)): assert g.g_dipbump(a, b, 3)[0] == 'unmeasured'
def test_known():
    assert g.g_known(1.0, [3.7])[0] == 'pass'
    assert g.g_known(1.40794 / 2, [1.40794])[0] == 'fail'          # half of known
    assert g.g_known(1.40794 * 7 / 3, [1.40794])[0] == 'fail'      # 7/3 ratio
    assert g.g_known(1.0, None)[0] == 'unmeasured'                  # failed look-up is not "no match"
    assert g.g_known(1.0, [])[0] == 'pass'
def test_width():
    assert g.g_width(8, 1.4)[0] == 'pass'; assert g.g_width(90, 1.4)[0] == 'fail'; assert g.g_width(1, 3.0)[0] == 'fail'
    assert g.g_width(NAN, 1)[0] == 'unmeasured'
def test_sectors():
    assert g.g_sectors(json.dumps({'1': 5, '2': 4}))[0] == 'pass'
    assert g.g_sectors(json.dumps({'1': 9, '2': 0.5}))[0] == 'fail'
    assert g.g_sectors(json.dumps({'1': 9}))[0] == 'unmeasured'
    assert g.g_sectors('not json')[0] == 'unmeasured'
    assert g.g_sectors(json.dumps({'1': 'nan', '2': 9}))[0] == 'unmeasured'
def test_single():
    assert g.g_single_dominance(0.2)[0] == 'pass'; assert g.g_single_dominance(0.8)[0] == 'fail'; assert g.g_single_dominance(None)[0] == 'unmeasured'
def test_first_fail_closed():
    assert g.first_fail([('a', ('pass', 1)), ('b', ('unmeasured', None))])[0] == 'b'
    assert g.first_fail([('a', ('pass', 1))]) is None
def test_canary():
    # mutation canary: a gate replaced by "always pass" must make some test above fail
    orig = g.g_width; g.g_width = lambda *a, **k: ('pass', 0)
    try:
        failed = False
        try: test_width()
        except AssertionError: failed = True
        assert failed
    finally:
        g.g_width = orig
