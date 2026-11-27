"""Under-1-day question, null side: does measuring the spin without the dips let upside-down sub-day signals through?

Replays every upside-down signal of USP slice 1 (searches/usp-kmdwarfs-2026-11-26/data/triage_inv.jsonl.gz):
re-measures only the spin (transit windows cut out, fine peak) on the same real light curve, keeps every other
frozen measurement, and runs periodic_gates_v5 (old spin) and v6 (new spin). Also reports how many of these
signals would get through if the flatness gate G1_oot were switched off, with and without G1_echo.
"""
import gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates
from transit import data, vet

v5, v6 = gates.load('periodic_gates', 5), gates.load('periodic_gates', 6)
rows = [json.loads(l) for l in gzip.open(os.path.join(ROOT, 'searches/usp-kmdwarfs-2026-11-26/data/triage_inv.jsonl.gz'), 'rt') if l.strip()]
rows = [r for r in rows if 'vet' in r]
cache, out = {}, []
for r in rows:
    V = r['vet']
    if r['tic'] not in cache:
        try:
            cache = {r['tic']: data.load(r['tic'])}
        except Exception as e:
            out.append(dict(tic=r['tic'], P=V['P'], error=repr(e)[:200])); continue
    rp, pw = vet.rotation(cache[r['tic']], mask=(V['P'], V['t0'], V['dur_h'] / 24))
    W = dict(V, rotP=rp, rotPow=pw)
    def first(cal, X, off=()):
        return gates.evaluate(X, r['star'], [], [], cal, disabled=off).first()
    out.append(dict(tic=r['tic'], P=V['P'], rotP_old=V['rotP'], rotP_new=rp, rotPow_new=pw,
                    v5=first(v5, V), v6=first(v6, W), v5_no_oot=first(v5, V, ('G1_oot',)), v6_no_oot=first(v6, W, ('G1_oot',))))
json.dump(out, open(os.path.join(HERE, '..', 'data', 'usp_null_replay.json'), 'w'), indent=1, default=str)
ok = [o for o in out if 'error' not in o]
n = lambda k: sum(o[k] is None for o in ok)
print(f"{len(rows)} upside-down signals, replayed {len(ok)}; passing every gate: v5 {n('v5')}, v6 {n('v6')}; "
      f"with G1_oot switched off: v5 {n('v5_no_oot')}, v6 {n('v6_no_oot')}; "
      f"G1_echo first failure in v6 without G1_oot: {sum(o['v6_no_oot'] is not None and o['v6_no_oot'][0] == 'G1_echo' for o in ok)}")
