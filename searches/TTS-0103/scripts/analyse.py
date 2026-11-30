"""Null cutoff for this sample, real-signal gates, verdict rows, numbers.json (shared rules, 28 Nov 2026).
  TT_MODEL=<id> TT_TOOLS=<repo>/tools python3 analyse.py RUN_DIR OUT_DIR [--record]
RUN_DIR holds triage.jsonl / triage_inv.jsonl (triage.py) and search_*.jsonl / search_inv_*.jsonl (srch.py), or the
gzipped copies in data/. Signals per star come from pipeline.candidate_rows and the cutoff from pipeline.null_cutoffs,
the same code for real and upside-down rows (AGENTS.md; docs/METHOD_AUDIT.md finding 4). The cutoff is the frozen
periodic_gates_v7 value unless an upside-down signal passing every other gate scores higher, so it is never loosened.
"""
import glob, gzip, json, os, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.environ['TT_TOOLS'])
import gates
from transit import record, pipeline

RUN, OUT = sys.argv[1], sys.argv[2]
CAL = gates.load('periodic_gates', 7)
FROZEN = dict(next(g for g in CAL['gates'] if g['id'] == 'G0_stat')['cut_by']['cuts'])


def rows(*pats):
    out = []
    for pat in pats:
        for f in sorted(glob.glob(os.path.join(RUN, pat))):
            op = gzip.open if f.endswith('.gz') else open
            out += [json.loads(l) for l in op(f, 'rt')]
    return out


S = rows('search_[0-9]*.jsonl', 'search.jsonl.gz')
SI = rows('search_inv_*.jsonl', 'search_inv.jsonl.gz')
T = rows('triage.jsonl', 'triage.jsonl.gz')
TI = rows('triage_inv.jsonl', 'triage_inv.jsonl.gz')


def by_star(tri):
    d = defaultdict(list)
    for r in tri: d[r['tic']].append(r)
    return d


BT, BTI = by_star(T), by_star(TI)
cut, null_pass = pipeline.null_cutoffs(list(BTI.values()), CAL)


def above(r): return (r['vet'].get('sde') or 0) > cut.get(r['vet'].get('search_mode'), 1e9)
def g0b_fail(r): return any(o[0].startswith('G0b') and o[1] == 'fail' for o in r['outcomes'])
def first_fail(r): return next((o[0] for o in r['outcomes'] if o[1] != 'pass' and not o[0].startswith('G0')), None)


cands = {tic: pipeline.candidate_rows(rs) for tic, rs in BT.items()}
abv = [r for rs in cands.values() for r in rs if 'outcomes' in r and above(r)]
known = [r for r in abv if g0b_fail(r)]
new = [r for r in abv if not g0b_fail(r)]
passed = [r for r in new if all(o[1] == 'pass' for o in r['outcomes'])]
def only_g1oot(r):
    bad = [o[0] for o in r['outcomes'] if o[1] != 'pass']
    return bad == ['G1_oot']
held = [r for r in new if only_g1oot(r)]  # G1_oot known too strict (fix thread): held for re-check, not ruled out
real_rows_above = [r for r in T if 'vet' in r and above(r)]
long_pass_below = sorted([(round(r['vet']['sde'], 2), r['tic'], round(r['vet']['P'], 2)) for rs in cands.values() for r in rs
                          if r['vet']['P'] > 20 and not above(r) and all(o[1] == 'pass' for o in r['outcomes'] if not o[0].startswith('G0'))],
                         reverse=True)[:5]
null_long = sorted([(round(r['vet']['sde'], 2), r['tic'], round(r['vet']['P'], 2)) for r in null_pass if r['vet']['P'] > 20], reverse=True)[:5]
band = lambda P: '<5' if P < 5 else '5-20' if P < 20 else '20-100' if P < 100 else '100+'
nums = dict(stars_searched=len(S), stars_null=len(SI), search_errors=sum('error' in r for r in S) + sum('error' in r for r in SI),
            triage_errors=sum('vet' not in r for r in T + TI),
            cutoffs=cut, frozen_v6=FROZEN,
            null_passing_other_gates=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['vet']['sde'], 2), mode=r['vet']['search_mode'])
                                      for r in sorted(null_pass, key=lambda r: -r['vet']['sde'])],
            null_peaks_vetted=sum('vet' in r for r in TI), real_peaks_vetted=sum('vet' in r for r in T),
            real_rows_above_cut=len(real_rows_above), real_signals_above_cut=len(abv), stars_above_cut=len({r['tic'] for r in abv}),
            above_cut_known=len(known), stars_known=sorted({r['tic'] for r in known}),
            above_cut_new=len(new), stars_new=len({r['tic'] for r in new}),
            new_first_fail=dict(Counter(first_fail(r) for r in new)),
            new_first_fail_by_period=dict(Counter(f"{band(r['vet']['P'])} d: {first_fail(r)}" for r in new)),
            held_for_recheck_g1oot_only=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['vet']['sde'], 2), mode=r['vet']['search_mode'],
                                              depth_ppm=round(r['vet'].get('depth', 0) * 1e6)) for r in held],
            new_passed_all_cheap=[dict(tic=r['tic'], P=r['vet']['P'], sde=r['vet']['sde']) for r in passed],
            real_long_best_below_cut=long_pass_below, null_long_best_passing_other_gates=null_long,
            new_detail=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['vet']['sde'], 1), mode=r['vet']['search_mode'],
                             depth_ppm=round(r['vet'].get('depth', 0) * 1e6), first_fail=first_fail(r)) for r in sorted(new, key=lambda r: -r['vet']['P'])],
            known_detail=[dict(tic=r['tic'], P=round(r['vet']['P'], 4), sde=round(r['vet']['sde'], 1),
                               gate=[o[0] for o in r['outcomes'] if o[0].startswith('G0b') and o[1] == 'fail']) for r in known])
os.makedirs(OUT, exist_ok=True)
json.dump(nums, open(os.path.join(OUT, 'numbers.json'), 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in nums.items() if k not in ('new_detail', 'known_detail', 'null_passing_other_gates')}, indent=1, default=float))

if '--record' in sys.argv:
    model = os.environ['TT_MODEL']
    # The shared verdicts table, passed in directly: record._vd() on main (991f7dc) imports transit.data.SHARED,
    # which no longer exists. Same table and rows either way; no result changes.
    sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as VD
    tv = 'periodic_gates_v7 (cutoffs from pipeline.null_cutoffs on this sample)'
    for inv, srch, cs, kind in ((False, S, cands, 'real'), (True, SI, {t: pipeline.candidate_rows(r) for t, r in BTI.items()}, 'inverted')):
        rec = record.Recorder('subgiants-south-cvz-s11', tv, model, data_kind=kind, source='searches/TTS-0103', vd=VD)
        for s in srch:
            tic = s['tic']
            if 'error' in s:
                rec.unmeasured(tic, 'search.screened', s['error']); continue
            rec.screened(tic, len(s.get('peaks', [])), max((p['sde'] for p in s.get('peaks', [])), default=None))
            for r in cs.get(tic, []):
                if 'outcomes' not in r or not above(r): continue
                sid = f"P={r['vet']['P']:.5f}d"
                for gid, o, v, c in r['outcomes']:
                    t = record.PERIODIC_TEST.get(gid)
                    if t is None: continue
                    v = v if isinstance(v, (int, float)) else None
                    if o == 'pass' and v is None and c not in (None, '', 'DISABLED'): o = 'info'
                    rec.run.add(tic, t, o, value=v, threshold=str(c), signal_id=sid)
                if not inv:
                    ok = all(o[1] == 'pass' for o in r['outcomes'])
                    if only_g1oot(r):
                        rec.verdict(tic, sid, 'unmeasured', 'held for re-check: failed only the flatness gate G1_oot, known to be too strict (fix in progress)')
                    else:
                        rec.verdict(tic, sid, 'pass' if ok else ('fail' if any(o[1] == 'fail' for o in r['outcomes']) else 'unmeasured'),
                                    'passed every cheap gate; deep tests pending' if ok else r['verdict'])
        if inv:
            for r in null_pass:
                rec.null_survivor(r['tic'], f"P={r['vet']['P']:.5f}d", sde=round(float(r['vet']['sde']), 2), mode=r['vet']['search_mode'])
        print(kind, rec.flush())
