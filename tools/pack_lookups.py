"""Copy the old one-file-per-star look-ups (ROOT/lookups/<kind>/...) into lccache's packed store
(ROOT/packs/<kind>/), then check that every file reads back byte-identical.

    python3 tools/pack_lookups.py            # copy + verify; deletes nothing
    python3 tools/pack_lookups.py --verify   # verify only

Safe to re-run at any time (threads still on the old lccache keep writing loose files until the
shared copy is updated): a file already in the store with the same or a newer fetch time is
skipped. It never deletes or changes a loose file; deleting them is a separate, approved step.
Writes a JSON report (counts, mismatches) to stdout.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lccache as lc  # noqa: E402

BATCH = 5000      # rows per pack part written by the migration


def legacy_files(kind, workers=16):
    """[(key, path)] for one kind. Key = file name without extension (what lccache looks up)."""
    top = lc._p("lookups", kind)
    subs, out = [], []
    for e in os.scandir(top):
        if e.is_dir():
            subs.append(e.path)
        elif e.is_file() and ".tmp-" not in e.name:
            out.append((os.path.splitext(e.name)[0], e.path))

    def ls(d):
        return [(os.path.splitext(e.name)[0], e.path) for e in os.scandir(d)
                if e.is_file() and ".tmp-" not in e.name]
    with ThreadPoolExecutor(workers) as ex:
        for part in ex.map(ls, subs):
            out += part
    return sorted(out)


def read_all(files, workers=32):
    def rd(kp):
        return kp[0], kp[1], lc._legacy_read(kp[1])
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(rd, files))


def migrate(kind, verify_only=False):
    files = legacy_files(kind)
    rows = read_all(files)
    unreadable = [p for k, p, r in rows if r is None]
    rows = [(k, p, r) for k, p, r in rows if r is not None]
    st = lc._store(kind)
    have = st.get_many([k for k, _, _ in rows])
    todo = {k: r for k, p, r in rows if k not in have or have[k][0] < r[0] - 1e-6}
    written = 0
    if not verify_only:
        items = sorted(todo.items())
        for i in range(0, len(items), BATCH):
            st.put_many(dict(items[i:i + BATCH]), flush=True)
            written += len(items[i:i + BATCH])
        st.listed = 0
    # verify: every loose file is in the store, byte-identical (or superseded by a newer row)
    got = st.get_many([k for k, _, _ in rows])
    missing = [p for k, p, r in rows if k not in got]
    differ = [p for k, p, r in rows if k in got and got[k][1] != r[1] and got[k][0] <= r[0] + 1e-6]
    newer = sum(1 for k, p, r in rows if k in got and got[k][1] != r[1] and got[k][0] > r[0] + 1e-6)
    return {"kind": kind, "loose_files": len(files), "unreadable": unreadable[:20],
            "n_unreadable": len(unreadable), "written": written, "missing": missing[:20],
            "n_missing": len(missing), "differ": differ[:20], "n_differ": len(differ),
            "superseded_by_newer_fetch": newer, "pack_files": len(os.listdir(lc._pack_dir(kind)))
            if os.path.isdir(lc._pack_dir(kind)) else 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--kinds", nargs="*")
    a = ap.parse_args()
    top = lc._p("lookups")
    kinds = a.kinds or sorted(e.name for e in os.scandir(top) if e.is_dir())
    t0 = time.time()
    rep = []
    for k in kinds:
        r = migrate(k, verify_only=a.verify)
        r["seconds"] = round(time.time() - t0, 1)
        print(json.dumps(r), flush=True)
        rep.append(r)
    ok = all(r["n_missing"] == 0 and r["n_differ"] == 0 and r["n_unreadable"] == 0 for r in rep)
    print(json.dumps({"ok": ok, "loose_files": sum(r["loose_files"] for r in rep),
                      "pack_files": sum(r["pack_files"] for r in rep), "root": lc.ROOT}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
