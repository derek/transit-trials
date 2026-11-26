"""(QLP run) Null cutoff for this sample, real-signal gates, verdict rows, numbers.json.
  TT_MODEL=<id> python3 analyse.py RUN_DIR OUT_DIR [--record]
Cutoff per score = max(periodic_gates_v5 cutoff, highest upside-down SDE that passes every other gate);
using the larger of the two never loosens the frozen cutoff.
"""
import glob, json, os, sys
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import gates
from transit import record, pipeline
RUN, OUT = sys.argv[1], sys.argv[2]
CAL = gates.load('periodic_gates', 5)
V4 = {'semi': 12.0, 'coherent': 14.86}
L = lambda p: [json.loads(l) for l in open(p)]
S = [json.loads(l) for f in sorted(glob.glob(f'{RUN}/search_[0-9]*.jsonl')) for l in open(f)]
SI = [json.loads(l) for f in sorted(glob.glob(f'{RUN}/search_inv_*.jsonl')) for l in open(f)]
T, TI = L(f'{RUN}/triage.jsonl'), L(f'{RUN}/triage_inv.jsonl')
ok_but_g0 = lambda r: 'outcomes' in r and all(o[1] == 'pass' for o in r['outcomes'] if not o[0].startswith('G0'))
cut, nullmax = {}, {}
for m in V4:
    s = sorted([(r['peak']['sde'], r['tic'], r['vet']['P']) for r in TI if r.get('peak', {}).get('mode') == m and ok_but_g0(r)], reverse=True)
    nullmax[m] = dict(sde=round(s[0][0], 2), tic=s[0][1], P=round(s[0][2], 4), n_passing=len(s)) if s else None
    cut[m] = max(V4[m], s[0][0] if s else 0)
def above(r): return r['peak']['sde'] > cut[r['peak']['mode']]
real = [r for r in T if 'outcomes' in r]
abv = [r for r in real if above(r)]
known = [r for r in abv if any(o[0].startswith('G0b') and o[1] == 'fail' for o in r['outcomes'])]
dups = [r for r in abv if r not in known and r.get('dup_of')]   # reuses a stronger signal's dips (RUNBOOK note, PR #38)
new = [r for r in abv if r not in known and not r.get('dup_of')]
passed = [r for r in new if all(o[1] == 'pass' for o in r['outcomes'])]
def first_fail(r): return next((o[0] for o in r['outcomes'] if o[1] != 'pass' and not o[0].startswith('G0')), None)
from collections import Counter
nums = dict(stars_searched=len(S), stars_null=len(SI), search_errors=sum('error' in r for r in S),
            cutoffs=cut, frozen_v4=V4, null_max_passing=nullmax,
            null_peaks_vetted=len([r for r in TI if 'outcomes' in r]),
            real_peaks_vetted=len(real), real_peaks_above_cut=len(abv), stars_above_cut=len({r['tic'] for r in abv}),
            above_cut_known=len(known), stars_known=sorted({r['tic'] for r in known}),
            above_cut_new=len(new), above_cut_copies=len(dups), new_first_fail=dict(Counter(first_fail(r) for r in new)),
            new_passed_all_cheap=[dict(tic=r['tic'], P=r['vet']['P'], sde=r['peak']['sde'], mode=r['peak']['mode']) for r in passed],
            new_detail=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['peak']['sde'], 1), mode=r['peak']['mode'],
                             depth_ppm=round(r['vet'].get('depth', 0) * 1e6), first_fail=first_fail(r)) for r in new],
            known_detail=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['peak']['sde'], 1),
                               gate=[o[0] for o in r['outcomes'] if o[0].startswith('G0b') and o[1] == 'fail']) for r in known])
os.makedirs(OUT, exist_ok=True)
json.dump(nums, open(f'{OUT}/numbers.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in nums.items() if k not in ('new_detail', 'known_detail')}, indent=1, default=float))
if '--record' in sys.argv:
    model = os.environ['TT_MODEL']
    tv = 'periodic_gates_v5 (cutoffs raised to this sample null where higher)'
    for inv, srch, tri, kind in ((False, S, T, 'real'), (True, SI, TI, 'inverted')):
        rec = record.Recorder('mdwarfs-south-cvz-faint-qlp', tv, model, data_kind=kind, source='searches/mdwarf-south-cvz-qlp-2026-11-26')
        by = {}
        for r in tri: by.setdefault(r['tic'], []).append(r)
        for s in srch:
            tic = s['tic']
            if 'error' in s:
                rec.unmeasured(tic, 'search.screened', s['error']); continue
            best = max((p['sde'] for p in s.get('peaks', [])), default=None)
            rec.screened(tic, len(s.get('peaks', [])), best)
            kept = []
            for r in sorted(by.get(tic, []), key=lambda r: -r.get('peak', {}).get('sde', 0)):
                if 'outcomes' not in r:
                    rec.unmeasured(tic, 'verdict', r.get('error', 'vet failed')); continue
                if not above(r): continue
                if pipeline.duplicate_of(r['vet'], kept) is not None: continue
                kept.append(r['vet'])
                sid = f"P={r['vet']['P']:.5f}d"
                res = gates.Result(r['outcomes'], r['verdict']) if hasattr(gates, 'Result') else None
                for gid, o, v, c in r['outcomes']:
                    t = record.PERIODIC_TEST.get(gid)
                    if t is None: continue
                    v = v if isinstance(v, (int, float)) else None
                    if o == 'pass' and v is None and c not in (None, '', 'DISABLED'): o = 'info'
                    rec.run.add(tic, t, o, value=v, threshold=str(c), signal_id=sid)
                ok = all(o[1] == 'pass' for o in r['outcomes'])
                if not inv:
                    rec.verdict(tic, sid, 'pass' if ok else ('fail' if any(o[1] == 'fail' for o in r['outcomes']) else 'unmeasured'),
                                'passed every cheap gate; deep tests pending' if ok else r['verdict'])
        print(kind, rec.flush())
