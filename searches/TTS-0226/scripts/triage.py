""" TTS-0226: copied from TTS-0223/scripts/triage.py; light curves through tools/hunt_kit.py.
Vet every search peak above an SDE floor with periodic_gates_v10 (real and upside-down).
  python3 triage.py RUN_DIR [--floor 8]   -> RUN_DIR/triage.jsonl, triage_inv.jsonl
"""
import glob, json, os, sys
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
from multiprocessing import Pool

import gates
from transit import pipeline
from transit.outcome import jsonable
RUN = sys.argv[1]
FLOOR = float(sys.argv[sys.argv.index('--floor') + 1]) if '--floor' in sys.argv else 8.0
CAL = gates.load('periodic_gates', 10)
# TTS-0149: the Gaia mirror (ARI Heidelberg) reset every connection on 2 Dec 2026 ~15:00Z (Gaia DR4 release day), and each
# attempt hung up to 300 s x 4 tries x 3 star-level tries. GAIA_FAST=1 gives Gaia look-ups one 30 s try, so an outage comes
# out as "Gaia not measured" (data.star sets gaia=None; the Gaia-based tests are then unmeasured) in seconds. Speed only:
# a look-up that answers gives the same row, and no cutoff or test changes.
if os.environ.get('GAIA_FAST'):
    import lccache as _lc
    _http0 = _lc._http
    def _http(url, **kw):
        if url == _lc.GAIA_TAP: kw.update(timeout=30, tries=1)
        return _http0(url, **kw)
    _lc._http = _http

def one(a):
    rec, inv = a
    try:
        with hk.loader_for_pipeline('data/tesscut_lc'):
            return pipeline.triage_star(rec, CAL, invert=inv, sde_floor=FLOOR)
    except Exception as e:
        return [dict(tic=rec['tic'], invert=inv, error=f'{type(e).__name__}: {e}', verdict='UNMEASURED')]

if __name__ == '__main__':
    for inv, pat, out in ((True, 'search_inv_*.jsonl', 'triage_inv.jsonl'), (False, 'search_[0-9]*.jsonl', 'triage.jsonl')):
        recs = [json.loads(l) for f in sorted(glob.glob(os.path.join(RUN, pat))) for l in open(f)]
        if os.environ.get('SKIP_DONE') and os.path.exists(os.path.join(RUN, out + '.done')): continue  # resume after a cut-off run
        with Pool(4) as p, open(os.path.join(RUN, out), 'w') as fh:
            for rows in p.imap_unordered(one, [(r, inv) for r in recs]):
                for r in rows:
                    fh.write(json.dumps(jsonable(r)) + '\n')
        print(out, len(recs), flush=True)
        open(os.path.join(RUN, out + '.done'), 'w').write(str(len(recs)))
