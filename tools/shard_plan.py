"""Deal blind-test stars to CI shards by expected cost, not by position (8 Dec 2026).

Why: the grade workflows used `row index % n == shard`. Stars with strong signals take far longer (Peel's extra passes,
TRICERATOPS), so one shard got most of them: Peel on set D (TT run 48115943812) had shard 0 done in 1 h and shard 7 in
4 h 37 min, and the run waits for the slowest.

pick(rows, shard, n): sort stars by expected cost (deepest dip first, a strong signal is the slow case; ties by
blind_id so the result never depends on file order), then deal them out in a snake (0..n-1, n-1..0, ...) so every shard
gets the same mix of heavy and light stars. Every star lands in exactly one shard, and which shard a star is in
changes nothing about its result (each star is run on its own). Uses only the blind id and the depth in sample.csv,
never a label.
"""


def cost(row):
    try:
        return float(row.get('depth_ppm') or 0)
    except ValueError:
        return 0.0


def order(rows):
    return sorted(rows, key=lambda r: (-cost(r), r['blind_id']))


def pick(rows, shard, n):
    rows = list(rows)
    out = []
    for k, r in enumerate(order(rows)):
        lap, pos = divmod(k, n)
        if (pos if lap % 2 == 0 else n - 1 - pos) == shard:
            out.append(r)
    return out
