"""Upside-down (null) run of the periodic search on the 500-star null sample, with every peak above the
SDE floor vetted and judged by the current periodic gates. Resumable; archive failures are retried on
the next call and never counted (they stay 'error' rows = unmeasured).

  NUMBA_NUM_THREADS=1 python3 run_null.py TICS.csv OUTDIR [--procs 4] [--floor 12] [--real] [--reuse OLD_SEARCH.jsonl OLD_TOOLS_DIR]

--reuse: the search of a star is copied from an earlier run when the prepared light curve (the only input
of the search) is bit-for-bit what the earlier code (OLD_TOOLS_DIR, a checkout of that commit's tools/) made;
otherwise it is searched again. Vetting and gates are always redone with the current code. Each search
record says which happened (reused: true/false).

--real runs the same thing on the light curves as they are (used for the known-TOI hosts).
"""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../tools'))
import gates  # noqa: E402
from transit import pipeline  # noqa: E402
from transit.outcome import jsonable  # noqa: E402

from transit.data import lc  # noqa: E402  (the shared cache module)

# Two workarounds for 26 Nov, in this driver only (the shared cache itself is untouched):
# 1. archive.stsci.edu dropped most connections; the same files come from MAST's download API.
# 2. every small write to the shared cache re-measured the whole shared folder on the network mount
#    (minutes each). Measure it once here; the cap arithmetic still runs on top of this number.
_url = lc.lc_url
lc.lc_url = lambda tic, source, sector: _url(tic, source, sector).replace(
    'https://archive.stsci.edu/hlsps/', 'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/')
import time  # noqa: E402
lc._usage[lc.ROOT] = [lc._dir_bytes(lc.ROOT), time.time() + 1e9]

A = sys.argv
INV = '--real' not in A
FLOOR = float(A[A.index('--floor') + 1]) if '--floor' in A else 12.0
PROCS = int(A[A.index('--procs') + 1]) if '--procs' in A else 4
CAL = gates.load('periodic_gates', 5)


REUSE = {}
OLD_TOOLS = None
if '--reuse' in A:
    i = A.index('--reuse')
    REUSE = {json.loads(l)['tic']: json.loads(l) for l in open(A[i + 1])}
    OLD_TOOLS = A[i + 2]


def _old_prep_sha(tic):
    """sha of prep() from the earlier code, computed in a separate interpreter."""
    import subprocess
    code = ("import sys,hashlib,numpy as np; sys.path.insert(0,%r); from transit import data,periodic; "
            "L=data.load(%d); st=data.star(%d,gaia=False); t,f,sd,_=periodic.prep(L,invert=%r,star=st); "
            "print(hashlib.sha256(t.tobytes()+f.tobytes()+np.float64(sd).tobytes()).hexdigest())" % (OLD_TOOLS, tic, tic, INV))
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
    return r.stdout.strip().splitlines()[-1] if r.returncode == 0 and r.stdout.strip() else None


def _search(tic):
    import hashlib
    import numpy as np
    from transit import data, periodic
    if tic in REUSE:
        try:
            L = data.load(tic); st = data.star(tic, gaia=False)
            t, f, sd, _ = periodic.prep(L, invert=INV, star=st)
            new = hashlib.sha256(t.tobytes() + f.tobytes() + np.float64(sd).tobytes()).hexdigest()
            if new == _old_prep_sha(tic):
                return dict(REUSE[tic], reused=True)
        except Exception:
            pass
    return dict(pipeline.search_star(tic, invert=INV), reused=False)


def one(tic):
    rec = _search(tic)
    if 'error' in rec:
        return rec, []
    try:
        rows = pipeline.triage_star(rec, CAL, invert=INV, sde_floor=FLOOR)
    except Exception as e:
        return dict(tic=tic, error=f'triage {type(e).__name__}: {e}'), []
    return rec, rows


if __name__ == '__main__':
    import csv
    tics = [int(r[0]) for r in list(csv.reader(open(A[1])))[1:]]
    out = A[2]; os.makedirs(out, exist_ok=True)
    tag = 'null' if INV else 'real'
    sp, tp = os.path.join(out, f'{tag}_search.jsonl'), os.path.join(out, f'{tag}_triage.jsonl')
    done = set()
    if os.path.exists(sp):
        done = {json.loads(l)['tic'] for l in open(sp) if '"error"' not in l[:200]}
    todo = [t for t in dict.fromkeys(tics) if t not in done]
    print(len(done), 'done,', len(todo), 'to do', flush=True)
    with Pool(PROCS) as p, open(sp, 'a') as fs, open(tp, 'a') as ft:
        for i, (rec, rows) in enumerate(p.imap_unordered(one, todo)):
            if 'error' in rec:
                print('unmeasured', rec['tic'], rec['error'][:150], flush=True)
                continue                                  # not written: retried on the next call
            fs.write(json.dumps(jsonable(rec)) + '\n'); fs.flush()
            for r in rows:
                ft.write(json.dumps(jsonable(r)) + '\n')
            ft.flush()
            if (i + 1) % 20 == 0:
                print(i + 1, '/', len(todo), flush=True)
