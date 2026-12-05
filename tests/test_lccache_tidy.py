"""One tidier at a time in lccache (29 Nov 2026).

On 29 Nov eight processes noticed "too many index parts" in the same second and each wrote its own
full merged copy of the index (8 x 103 MB), which put the shared folder over its cap and made every
look-up write fail. These tests check: many processes noticing at once leave one merged copy, not
many; copies left by an earlier race are merged by the next writer with every row kept; a fresh
lease held by someone else is respected and a stale one is taken over; the same for pack bases.
"""
import multiprocessing as mp
import os
import time

import pytest

from test_lccache_packs import _load, _files


@pytest.fixture
def lc(tmp_path, monkeypatch):
    lccache = _load()
    monkeypatch.setattr(lccache, "ROOT", str(tmp_path / "shared"))
    monkeypatch.setattr(lccache, "BULK", str(tmp_path / "bulk"))
    monkeypatch.setattr(lccache, "_stores", {})
    # DIPLO <= 0.6 kept folder sizes in a module dict `_usage`; 0.7 keeps them in a counter file inside each
    # cache folder (fresh in tmp_path), so there is nothing in memory to reset there.
    monkeypatch.setattr(lccache, "_usage", {}, raising=False)
    monkeypatch.setattr(lccache, "TIDY_SETTLE_SECONDS", 0.5, raising=False)
    os.makedirs(lccache.ROOT)
    yield lccache
    lccache._stores.clear()


def _parts(lc):
    d = lc._p("index", "parts")
    # DIPLO 0.7 writes the merged index gzipped (.csv.gz); plain .csv parts are still read
    return sorted(x for x in os.listdir(d) if x.endswith((".csv", ".csv.gz"))) if os.path.isdir(d) else []


def _write_parts(lc, n, start=0):
    for i in range(start, start + n):
        lc._record([dict(tic=str(i), source="tess-spoc", sector="1", status="ok", n_points="10",
                         path="x/%d" % i, fetched_utc="2026-11-29T00:00:%02dZ" % (i % 60), url="u")],
                   flush_at=10 ** 9)
        with lc._lock:
            lc._flush_locked()


def _rows(lc):
    import pandas as pd
    d = lc._p("index", "parts")
    return pd.concat([pd.read_csv(os.path.join(d, f), dtype=str) for f in _parts(lc)]).drop_duplicates()


def _notice(lc, barrier):
    barrier.wait()
    lc._maybe_compact_index()


def test_many_processes_at_once_leave_one_merged_copy(lc):
    _write_parts(lc, lc.INDEX_COMPACT_PARTS + 5)
    ctx = mp.get_context("fork")
    barrier = ctx.Barrier(8)
    ps = [ctx.Process(target=_notice, args=(lc, barrier)) for _ in range(8)]
    for p in ps:
        p.start()
    for p in ps:
        p.join(120)
    names = _parts(lc)
    assert sum("-merged-" in x for x in names) == 1, names     # was 8 before the lease
    assert len(_rows(lc)) == lc.INDEX_COMPACT_PARTS + 5
    assert not os.path.exists(lc._p("index", "compact.lease"))


def test_leftover_merged_copies_are_merged_by_the_next_writer(lc):
    import shutil
    _write_parts(lc, 6)
    lc.compact_index()
    d = lc._p("index", "parts")
    first = _parts(lc)[0]
    shutil.copy(os.path.join(d, first), os.path.join(d, first.replace("-merged-", "-merged-copy-")))
    _write_parts(lc, 6, start=6)             # two identical merged copies (as after a race) + new parts
    assert sum("-merged-" in x for x in _parts(lc)) == 2
    lc._maybe_compact_index()                # far below INDEX_COMPACT_PARTS, but leftovers exist
    names = _parts(lc)
    assert len(names) == 1 and "-merged-" in names[0]
    assert len(_rows(lc)) == 12


def test_fresh_lease_is_respected_and_stale_lease_taken_over(lc):
    _write_parts(lc, lc.INDEX_COMPACT_PARTS + 2)
    lease = lc._p("index", "compact.lease")
    with open(lease, "w") as f:
        f.write("someone-else")
    lc._maybe_compact_index()
    assert not any("-merged-" in x for x in _parts(lc))       # skipped: another process holds it
    old = time.time() - lc.TIDY_LEASE_SECONDS - 60
    os.utime(lease, (old, old))
    lc._maybe_compact_index()
    assert sum("-merged-" in x for x in _parts(lc)) == 1 and len(_parts(lc)) == 1
    assert not os.path.exists(lease)


def test_pack_leftover_bases_are_merged(lc):
    st = lc._store("tic")
    st.put_many({"1": (100.0, b"a")}); st.put_many({"2": (100.0, b"b")})
    st.compact()
    st.put_many({"3": (100.0, b"c")}); st.put_many({"4": (100.0, b"d")})
    names = [n for n in _files(lc, "tic") if n.startswith("part-")]
    for n in names:                          # make a second base by hand, as a racing merge would
        os.rename(os.path.join(lc._pack_dir("tic"), n), os.path.join(lc._pack_dir("tic"), "base-" + n[5:]))
    st.listed = 0.0
    assert sum(n.startswith("base-") for n in _files(lc, "tic")) == 3
    st._maybe_compact()
    files = [n for n in _files(lc, "tic") if n.endswith(".sqlite")]
    assert len(files) == 1 and files[0].startswith("base-")
    lc._stores.clear()
    got = lc._store("tic").get_many(["1", "2", "3", "4"])
    assert {k: v[1] for k, v in got.items()} == {"1": b"a", "2": b"b", "3": b"c", "4": b"d"}
