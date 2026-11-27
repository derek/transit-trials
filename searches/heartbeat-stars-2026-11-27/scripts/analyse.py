"""Null cutoff, heartbeat gates, known-variable match, verdict rows, numbers.json.
  TT_MODEL=<id> python3 analyse.py RUN_DIR OUT_DIR [--record]
Real run = search for BRIGHTENINGS (light curve flipped); null = same search for dips (right way up).
Gates: periodic_gates_v6, except G3_size and G4_dur (planet size and planet transit length: they do not
apply to a heartbeat flash) and G0b (TOI/TCE lists are dips, not flashes), recorded as not applicable,
for the real run and the null alike. Known check instead: VSX or Gaia DR3 eclipsing binary within 60"
whose period matches at n/m <= 10 (gates.period_match).
Cutoff per score = max(periodic_gates_v6 cutoff, highest null SDE passing every other gate): never looser.
"""
import glob, json, os, sys
from collections import Counter
sys.path.insert(0, os.environ.get('TT_TOOLS', '/home/user/transit-trial/tools'))
import gates
from transit import record, pipeline
RUN, OUT = sys.argv[1], sys.argv[2]
CAL = gates.load('periodic_gates', 6)
V6 = {'semi': 12.0, 'coherent': 14.86}
NA_PLANET = ('G3_size', 'G4_dur', 'G0b_known', 'G0b_tce')
# heartbeat gate set: also leaves out G1_sec and G1_oot, because a heartbeat flash comes with a dip beside it
# and wavy light around it (24 planted fakes: every found one failed one of these two). Symmetric signals
# (pulsation, spots, ellipsoidal) then show up equally in the dip null and raise the cutoff.
NA_HB = NA_PLANET + ('G1_sec', 'G1_oot')
GATESET = os.environ.get('HB_GATESET', 'heartbeat')
NA = NA_HB if GATESET == 'heartbeat' else NA_PLANET
L = lambda pat: [json.loads(l) for f in sorted(glob.glob(f'{RUN}/{pat}')) for l in open(f)]
S, SI = L('bright_[0-9].jsonl'), L('dip_[0-9].jsonl')
flat = lambda X: [row for x in X for row in x['rows']]
T, TI = flat(L('tri_bright_[0-9].jsonl')), flat(L('tri_dip_[0-9].jsonl'))
K = {r['TIC']: r for r in json.load(open(f'{RUN}/known_cones.json'))}
def gate_ok(r):   # every applicable gate except the search statistic
    return 'outcomes' in r and all(o[1] == 'pass' for o in r['outcomes'] if not o[0].startswith('G0') and o[0] not in NA)
cut, nullmax = {}, {}
for m in V6:
    s = sorted([(r['peak']['sde'], r['tic'], r['vet']['P']) for r in TI if r.get('peak', {}).get('mode') == m and gate_ok(r)], reverse=True)
    nullmax[m] = dict(sde=round(s[0][0], 2), tic=s[0][1], P=round(s[0][2], 4), n_passing=len(s)) if s else None
    cut[m] = max(V6[m], s[0][0] if s else 0)
def above(r): return r['peak']['sde'] > cut[r['peak']['mode']]
def known_match(r):
    k = K.get(r['tic'], {}); P = r['vet']['P']; hits = []
    for v in k.get('vsx') or []:
        try: pv = float(v.get('period'))
        except (TypeError, ValueError): continue
        if pv == pv and pv > 0 and gates.period_match(P, [pv], CAL):
            hits.append(f"VSX {v.get('name')} {v.get('variability_type')} P={pv}")
    for g in k.get('gaia_eb') or []:
        if float(g.get('sep', 999)) <= 60 and g.get('frequency'):
            pg = 1 / float(g['frequency'])
            if gates.period_match(P, [pg, 2 * pg], CAL):
                hits.append(f"Gaia DR3 EB {g['source_id']} P={pg:.5f} sep={float(g['sep']):.0f}\"")
    return hits
real = [r for r in T if 'outcomes' in r]
abv = [r for r in real if above(r)]
for r in abv: r['known'] = known_match(r)
known = [r for r in abv if r['known']]
dups = [r for r in abv if not r['known'] and r.get('dup_of')]
new = [r for r in abv if not r['known'] and not r.get('dup_of')]
passed = [r for r in new if gate_ok(r)]
def first_fail(r): return next((o[0] for o in r['outcomes'] if o[1] != 'pass' and not o[0].startswith('G0') and o[0] not in NA), None)
d = lambda r: dict(tic=r['tic'], P=round(r['vet']['P'], 5), sde=round(r['peak']['sde'], 1), mode=r['peak']['mode'],
                   amp_ppm=round(r['vet'].get('depth_ppm', 0)), dur_h=round(r['vet'].get('dur_h', 0), 2),
                   first_fail=first_fail(r), known=r.get('known'), dup_of=r.get('dup_of'))
nums = dict(gate_set=GATESET, not_applied=list(NA), stars_in_sample=210, stars_searched=len(S), stars_null=len(SI),
            search_errors=[dict(tic=r['tic'], error=r['error'][:120]) for r in S if 'error' in r],
            cutoffs=cut, frozen_v6=V6, null_max_passing=nullmax,
            null_peaks_vetted=len([r for r in TI if 'outcomes' in r]), null_vet_errors=len([r for r in TI if 'outcomes' not in r]),
            real_peaks_vetted=len(real), real_vet_errors=len([r for r in T if 'outcomes' not in r]),
            real_peaks_above_cut=len(abv), stars_above_cut=len({r['tic'] for r in abv}),
            above_cut_known=len(known), above_cut_new=len(new), above_cut_copies=len(dups),
            new_first_fail=dict(Counter(first_fail(r) for r in new)),
            passed_all_cheap=[d(r) for r in passed], new_detail=[d(r) for r in new], known_detail=[d(r) for r in known],
            top_real_below_cut=[d(r) for r in sorted([r for r in real if not above(r) and gate_ok(r)], key=lambda r: -r['peak']['sde'])[:8]])
os.makedirs(OUT, exist_ok=True)
json.dump(nums, open(f'{OUT}/numbers_{GATESET}.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in nums.items() if k not in ('new_detail',)}, indent=1, default=float))
if '--record' in sys.argv:
    model = os.environ['TT_MODEL']
    tv = 'periodic_gates_v6 minus G3_size/G4_dur/G0b (not applicable to heartbeat flashes); cutoffs raised to this sample null where higher'
    for inv, srch, tri, kind in ((False, S, T, 'real'), (True, SI, TI, 'inverted')):
        rec = record.Recorder('heartbeat-af-south-cvz', tv, model, data_kind=kind, source='searches/heartbeat-stars-2026-11-27')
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
                sid = f"P={r['vet']['P']:.5f}d {'flash' if not inv else 'dip'}"
                for gid, o, v, c in r['outcomes']:
                    if gid in NA_PLANET: continue
                    if gid in NA: o = 'info'          # measured, but not used for a heartbeat (see NA_HB)
                    t = record.PERIODIC_TEST.get(gid)
                    if t is None: continue
                    v = v if isinstance(v, (int, float)) else None
                    if o == 'pass' and v is None and c not in (None, '', 'DISABLED'): o = 'info'
                    rec.run.add(tic, t, o, value=v, threshold=str(c), signal_id=sid)
                if not inv:
                    if r.get('known'):
                        rec.verdict(tic, sid, 'fail', 'known variable: ' + '; '.join(r['known'])[:200])
                    else:   # no gate set separates heartbeats from pulsation yet (README): never a pass or a fail
                        rec.verdict(tic, sid, 'unmeasured',
                                    'heartbeat search has no working gate set yet: planted heartbeats fail the planet gates '
                                    f'(this signal first fails {first_fail(r)}); see searches/heartbeat-stars-2026-11-27')
        print(kind, rec.flush())
