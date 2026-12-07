"""The scorecard's multi-planet lines (deep_multi_*, tests/data/multi_planet_tois.csv): the list is what its README
says, the count is right, a star that could not be measured is never a pass, and no listed star is in a blind set."""
import csv, glob, os

import scorecard as sc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_list_is_confirmed_planets_on_stars_with_several():
    multi = sc._multi()
    rows = list(csv.DictReader(open(sc.MULTI_PLANETS)))
    assert all(r['disposition'] in sc.CONFIRMED for r in rows)
    by = {}
    for t in multi:
        by.setdefault(t['tic'], []).append(t)
    assert len(by) == 30 and all(len(v) >= 2 for v in by.values())
    assert all(sum(not t['weaker'] for t in v) == 1 for v in by.values())      # one deepest planet per star
    assert sc.DENOM['deep_multi_found'] == len(multi) and sc.DENOM['deep_multi_weaker_pass'] == len(multi) - 30
    assert 259377017 not in by                                                # TOI-270 prompted Peel: not in its own check


def test_no_listed_star_is_in_a_blind_set_or_the_fresh_scorecard():
    tics = {t['tic'] for t in sc._multi()}
    # the sealed blind sets A to D and the fresh scorecard set: the stars a pull request is graded on
    files = [os.path.join(ROOT, 'searches', s, 'data', 'sample.csv')
             for s in ('TTS-0195', 'TTS-0199', 'TTS-0209', 'TTS-0228')]
    files += glob.glob(os.path.join(ROOT, 'searches', 'TTS-0069', 'data', 'fresh_sample*.csv'))
    assert len(files) >= 5
    for f in files:
        rows = list(csv.DictReader(open(f)))
        key = next(k for k in rows[0] if k.lower() in ('tic', 'tic_id'))
        assert not tics & {int(float(r[key])) for r in rows if r[key]}, f


def test_counts_and_unmeasured_is_never_a_pass():
    multi = [dict(toi='1.01', tic=1, P=10.0, weaker=False), dict(toi='1.02', tic=1, P=3.0, weaker=True),
             dict(toi='2.01', tic=2, P=5.0, weaker=False), dict(toi='2.02', tic=2, P=7.0, weaker=True)]
    by = {1: dict(signals=[dict(P=10.001, ok=True), dict(P=3.0001, ok=False), dict(P=6.0, ok=True)]),
          2: dict(error='archive down')}
    m, unmeasured = sc.multi_metrics(multi, by)
    assert m == dict(deep_multi_found=2, deep_multi_pass=1, deep_multi_weaker_pass=0) and unmeasured == 1
    by[1]['signals'][1]['ok'] = True
    assert sc.multi_metrics(multi, by)[0] == dict(deep_multi_found=2, deep_multi_pass=2, deep_multi_weaker_pass=1)
