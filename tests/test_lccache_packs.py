"""Packed look-up store in lccache: star look-ups live in a few immutable SQLite files per kind
instead of one file per star (the project folder allows only 50,000 files).

Checks: rows read back byte-identical; newest row wins; buffered rows are visible in-process and
written at flush; several processes writing and packing at once lose nothing; old one-file-per-star
copies are still read; the sector-list age rule still works; the public look-ups use the store.
"""
import json
import multiprocessing as mp
import os
import sys
import time

import pytest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")


def _load():
    """This repo's tools/lccache.py as a fresh module (another test may have imported the shared
    project-folder copy under the name 'lccache')."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("lccache_under_test", importlib.util.find_spec('lccache').origin)   # the installed DIPLO copy
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def lc(tmp_path, monkeypatch):
    lccache = _load()
    monkeypatch.setattr(lccache, "ROOT", str(tmp_path / "shared"))
    monkeypatch.setattr(lccache, "BULK", str(tmp_path / "bulk"))
    monkeypatch.setattr(lccache, "_stores", {})
    # DIPLO <= 0.6 kept folder sizes in a module dict `_usage`; 0.7 keeps them in a counter file inside each
    # cache folder (fresh in tmp_path), so there is nothing in memory to reset there.
    monkeypatch.setattr(lccache, "_usage", {}, raising=False)
    os.makedirs(lccache.ROOT)
    yield lccache
    lccache._stores.clear()


def _files(lc, kind):
    d = lc._pack_dir(kind)
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def test_roundtrip_identical_bytes(lc):
    st = lc._store("tic")
    blobs = {str(i): json.dumps({"ID": i, "x": "é" * i, "v": [1.5, None]}).encode() for i in range(300)}
    st.put_many(blobs)
    assert len(_files(lc, "tic")) == 1
    lc._stores.clear()                       # a fresh reader (another process) sees the same bytes
    got = lc._store("tic").get_many(list(blobs) + ["nope"])
    assert {k: v[1] for k, v in got.items()} == blobs


def test_newest_row_wins_and_compaction(lc):
    st = lc._store("sectors")
    st.put_many({"1": (100.0, b"old"), "2": (100.0, b"two")})
    st.put_many({"1": (200.0, b"new")})
    st.put_many({"1": (150.0, b"middle")})
    assert st.get("1") == (200.0, b"new")
    n, merged = lc.compact_packs(["sectors"])["sectors"]
    assert (n, merged) == (2, 3)
    names = _files(lc, "sectors")
    assert len(names) == 1 and names[0].startswith("base-")
    lc._stores.clear()
    st = lc._store("sectors")
    assert st.get("1") == (200.0, b"new") and st.get("2") == (100.0, b"two")


def test_buffered_rows_visible_then_flushed(lc):
    st = lc._store("gaia_cone")
    st.put_many({"tic1_r60": b"a,b\n1,2\n"}, flush=False)
    assert _files(lc, "gaia_cone") == []                 # still in memory
    assert st.get("tic1_r60")[1] == b"a,b\n1,2\n"       # but readable in this process
    lc.flush_packs()
    assert len(_files(lc, "gaia_cone")) == 1


def test_auto_compaction_keeps_file_count_small(lc, monkeypatch):
    monkeypatch.setattr(lc, "PACK_COMPACT_PARTS", 5)
    st = lc._store("tic")
    for i in range(40):
        st.put_many({str(i): b"row%d" % i})
    assert len(_files(lc, "tic")) <= 6
    lc._stores.clear()
    got = lc._store("tic").get_many([str(i) for i in range(40)])
    assert {k: v[1] for k, v in got.items()} == {str(i): b"row%d" % i for i in range(40)}


def _writer(root, bulk, w, n):
    os.environ["LCCACHE_ROOT"], os.environ["LCCACHE_BULK"] = root, bulk
    lc = _load()
    lc.PACK_COMPACT_PARTS = 3                # compact very often, to provoke races
    st = lc._store("tic")
    for i in range(n):
        st.put_many({"w%d_%d" % (w, i): b"%d:%d" % (w, i)})
        if i % 7 == 0:
            lc.compact_packs(["tic"])


def test_concurrent_writers_and_compactions_lose_nothing(tmp_path):
    root, bulk = str(tmp_path / "shared"), str(tmp_path / "bulk")
    os.makedirs(root)
    ctx = mp.get_context("spawn")
    procs = [ctx.Process(target=_writer, args=(root, str(tmp_path / ("bulk%d" % w)), w, 30)) for w in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join(120)
        assert p.exitcode == 0
    lc = _load()
    lc.ROOT, lc.BULK = root, bulk
    want = {"w%d_%d" % (w, i): b"%d:%d" % (w, i) for w in range(4) for i in range(30)}
    got = lc._store("tic").get_many(list(want))
    assert {k: v[1] for k, v in got.items()} == want
    assert len(_files(lc, "tic")) < 20                 # 120 writes, few files


def test_reader_survives_file_compacted_away(lc):
    a = lc._store("tic")
    a.put_many({"1": b"one"})
    b = lc._PackStore("tic")                 # a second process, already listed the old part
    assert b.get("1")[1] == b"one"
    a.put_many({"2": b"two"})
    lc.compact_packs(["tic"])
    b.listed = 0
    assert b.get("1")[1] == b"one" and b.get("2")[1] == b"two"


def test_damaged_pack_is_not_a_silent_value(lc):
    """Go-red: a pack that is not a valid SQLite file is skipped (reads as 'not cached', so the
    look-up is fetched again), never returned as data."""
    d = lc._pack_dir("tic")
    os.makedirs(d)
    with open(os.path.join(d, "part-bad.sqlite"), "wb") as f:
        f.write(b"this is not sqlite")
    assert lc._store("tic").get_many(["1"]) == {}


def test_public_lookups_use_store_and_legacy_files(lc, monkeypatch):
    # an old one-file-per-star TIC row is still read
    old = lc._legacy_json_path("tic", "123")
    os.makedirs(os.path.dirname(old))
    with open(old, "w") as f:
        json.dump({"ID": 123, "ra": 10.0, "dec": -5.0, "_fetched_utc": "x"}, f)
    calls = []

    def fake_chunk(ids):
        calls.append(list(ids))
        return {i: {"ID": int(i), "ra": 1.0, "dec": 2.0} for i in ids if i != "999"}
    monkeypatch.setattr(lc, "_tic_chunk", fake_chunk)
    df = lc.tic_info([123, 456, 999])
    assert calls == [["456", "999"]]                    # 123 came from the old file, no download
    assert dict(zip(df._tic, df.ra))["123"] == 10.0
    assert df.set_index("_tic").loc["999", "_missing"] is True
    assert len(_files(lc, "tic")) == 1                  # one pack file for the whole batch
    assert not os.path.exists(lc._legacy_json_path("tic", "456"))
    lc._stores.clear()
    lc.tic_info([456, 999])
    assert calls == [["456", "999"]]                    # now cached: nothing fetched again


def test_sector_list_age_rule(lc, monkeypatch):
    monkeypatch.setattr(lc, "_coords", lambda tic: (1.0, 2.0))
    n = {"http": 0}

    def fake_http(url, **kw):
        n["http"] += 1
        return json.dumps({"results": [{"sector": 5, "camera": 1, "ccd": 2}]}).encode()
    monkeypatch.setattr(lc, "_http", fake_http)
    assert lc.sectors_observed(77) == [5]
    assert lc.sectors_observed(77) == [5] and n["http"] == 1
    lc._store("sectors").put_many({"77": (time.time() - 40 * 86400, b'{"sectors": [1]}')})
    assert lc.sectors_observed(77) == [5] and n["http"] == 2   # 40-day-old list is refreshed
    lc.flush_packs()
    lc._stores.clear()
    assert lc.sectors_observed(77) == [5] and n["http"] == 2


def test_cone_roundtrip(lc, monkeypatch):
    import pandas as pd
    df0 = pd.DataFrame({"source_id": [1, 2], "sep_arcsec": [0.5, 30.25]})
    monkeypatch.setattr(lc, "_tap_csv", lambda url, q: df0)
    a = lc.gaia_cone(None, 10.0, 20.0, radius_arcsec=60)
    lc.flush_packs()
    lc._stores.clear()
    monkeypatch.setattr(lc, "_tap_csv", lambda url, q: pytest.fail("should be cached"))
    b = lc.gaia_cone(None, 10.0, 20.0, radius_arcsec=60)
    pd.testing.assert_frame_equal(a, b)


def test_migration_tool_copies_and_verifies(lc):
    sys.path.insert(0, TOOLS)
    import pack_lookups
    pack_lookups.lc = lc
    files = {}
    for kind, rel, body in [("tic", "0000/5.json", b'{"ID": 5}'), ("tic", "0038/38699429.json", b'{"ID": 3}'),
                            ("gaia_cone", "tic5_r60.csv", b"a\n1\n"),
                            ("spoc2min_prefix", "s0001.json", b'{"prefix": ["t", "0120"]}')]:
        p = os.path.join(lc.ROOT, "lookups", kind, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(body)
        files[p] = body
    r = pack_lookups.migrate("tic")
    assert (r["loose_files"], r["written"], r["n_missing"], r["n_differ"]) == (2, 2, 0, 0)
    assert pack_lookups.migrate("tic")["written"] == 0           # re-run: nothing new to copy
    pack_lookups.migrate("gaia_cone"), pack_lookups.migrate("spoc2min_prefix")
    assert all(open(p, "rb").read() == b for p, b in files.items())   # loose files untouched
    lc._stores.clear()
    assert lc.tic_info(38699429) == {"ID": 3}
    assert lc._spoc2min_prefix(1) == ["t", "0120"]


def test_index_parts_merge_without_loss(lc, monkeypatch):
    monkeypatch.setattr(lc, "INDEX_COMPACT_PARTS", 4)
    monkeypatch.setattr(lc, "_pending", [])
    for i in range(30):
        lc._record([dict(tic=i, source="qlp", sector=1, status="ok", n_points=i, path="p%d" % i,
                         fetched_utc="2026-11-26T00:00:%02dZ" % i, url="u")], flush_at=1)
    parts = os.listdir(os.path.join(lc.ROOT, "index", "parts"))
    assert len(parts) <= 5
    df = lc.index()
    assert sorted(df.tic.astype(int)) == list(range(30))
    assert lc.compact_index()[0] == 30
    assert len(os.listdir(os.path.join(lc.ROOT, "index", "parts"))) == 1
