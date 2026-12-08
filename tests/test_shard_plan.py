import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import shard_plan as sp


def rows():
    return [dict(blind_id=f'S{i:03d}', depth_ppm=str((i * 7919) % 1000 * 10)) for i in range(40)]


def test_every_star_in_exactly_one_shard():
    R = rows()
    got = [r['blind_id'] for s in range(8) for r in sp.pick(R, s, 8)]
    assert sorted(got) == sorted(r['blind_id'] for r in R)


def test_heavy_stars_are_spread_out():
    R = rows()
    top8 = {r['blind_id'] for r in sp.order(R)[:8]}
    for s in range(8):
        assert len({r['blind_id'] for r in sp.pick(R, s, 8)} & top8) == 1


def test_file_order_does_not_matter():
    R = rows()
    assert sp.pick(R, 3, 8) == sp.pick(list(reversed(R)), 3, 8)


def test_more_shards_than_stars():
    R = rows()[:3]
    assert sum(len(sp.pick(R, s, 8)) for s in range(8)) == 3
