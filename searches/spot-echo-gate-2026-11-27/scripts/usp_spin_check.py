"""Under-1-day question: did G1_rot reject planted sub-day planets because the 'spin' was the planet's own dips?

Replays every found fake of USP slice 1 (searches/usp-kmdwarfs-2026-11-26/data/injections.jsonl) that first
failed G1_rot: plants the same fake in the same real light curve, then measures the spin the old way (all data)
and the new way (the fake's transit windows cut out), and runs G1_rot and G1_echo (periodic_gates_v6) on both.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gates
from transit import data, inject, vet

cal = gates.load('periodic_gates', 6)
G = {g['id']: g for g in cal['gates']}
rows = [json.loads(l) for l in open(os.path.join(ROOT, 'searches/usp-kmdwarfs-2026-11-26/data/injections.jsonl'))]
todo = [r for r in rows if r.get('recovered') and r.get('first_fail') == 'G1_rot']
out = []
for r in todo:
    rec = dict(tic=r['tic'], P=r['P'], dur_h=r['dur_h'], depth=r['depth'])
    try:
        L = inject.periodic(data.load(r['tic']), r['P'], r['t0'], r['dur_h'], r['depth'])
    except Exception as e:
        rec['error'] = repr(e)[:200]; out.append(rec); continue
    for key, m in (('old', None), ('new', (r['P'], r['t0'], r['dur_h'] / 24))):
        rp, pw = vet.rotation(L, mask=m)
        V = dict(P=r['P'], rotP=rp, rotPow=pw)
        res = dict((g, o) for g, o, _, _ in gates.evaluate(V, {}, [], [], dict(cal, gates=[G['G1_rot'], G['G1_echo']])).outcomes)
        rec[key] = dict(rotP=rp, rotPow=pw, P_over_rotP=r['P'] / rp, G1_rot=res['G1_rot'], G1_echo=res['G1_echo'])
    out.append(rec)
    print(rec, flush=True)
json.dump(out, open(os.path.join(HERE, '..', 'data', 'usp_spin_check.json'), 'w'), indent=1)
ok = [o for o in out if 'error' not in o]
print(f"{len(todo)} fakes first failed G1_rot; replayed {len(ok)}; "
      f"old way fail G1_rot {sum(o['old']['G1_rot'] == 'fail' for o in ok)}; "
      f"new way fail G1_rot {sum(o['new']['G1_rot'] == 'fail' for o in ok)}, G1_echo {sum(o['new']['G1_echo'] == 'fail' for o in ok)}")
