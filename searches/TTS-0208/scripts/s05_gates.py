"""DIPLO periodic gates (frozen periodic_gates_vN, nothing changed) on the top peaks of the stars that dip, real and
upside down. QLP stars: data.load is swapped for the SPOC-else-QLP loader of s02 (same light curve the search used)."""
import json, sys, numpy as np
sys.path.insert(0, 'scripts')
import gates
from transit import pipeline
from transit.outcome import jsonable
import s02_search as S
V = int(sys.argv[1]); TICS = [int(x) for x in sys.argv[2:]]
cal = gates.load('periodic_gates', V)
_orig = pipeline.data.load
def _load(tic):
    try: return _orig(tic)
    except pipeline.data.Unavailable: pass
    pipeline.data.load = _orig   # S.load calls data.load itself: restore it while it runs, or it recurses
    try: return S.load(tic)[0]   # TTS-0205: QLP, else own TESScut photometry (same light curve the search used)
    finally: pipeline.data.load = _load
pipeline.data.load = _load
R = {(r['tic'], r['mode']): r for r in map(json.loads, open('data/search.jsonl'))}
out = []
for tic in TICS:
    for mode, inv in (('real', False), ('inverted', True)):
        rec = dict(R[(tic, mode)]); rec['peaks'] = rec['peaks'][:3]
        try: rows = pipeline.triage_star(rec, cal, invert=inv)
        except Exception as e: rows = [dict(tic=tic, invert=inv, verdict='UNMEASURED', error=f'{type(e).__name__}: {e}'[:300])]
        for r in rows:
            out.append(r); p = r.get('peak', {})
            print(tic, mode, round(p.get('P', 0), 4), round(p.get('sde', 0), 1), r.get('verdict'), r.get('dup_of', ''),
                  [o for o in r.get('outcomes', []) if str(o[1]).lower() not in ('pass', 'true')][:8], r.get('error', ''), flush=True)
json.dump(jsonable(out), open(f'data/gates_v{V}.json', 'w'), indent=1, default=str)
