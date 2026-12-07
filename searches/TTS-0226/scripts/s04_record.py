"""Verdicts rows for the Q-0109 search (TTS-0226): same recording code as TTS-0223/scripts/analyse.py --record (screened,
every gate of every real/upside-down signal above the cutoff, verdict, null survivors). Run from work/: TT_MODEL=<id> python3 ../scripts/s04_record.py"""
import os, sys, json, glob
from collections import defaultdict
import gates
from transit import record, pipeline
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as VD
CAL = gates.load('periodic_gates', 10)
def rows(p): return [json.loads(l) for f in sorted(glob.glob(p)) for l in open(f)]
S, SI, T, TI = rows('run/search_[0-9]*.jsonl'), rows('run/search_inv_*.jsonl'), rows('run/triage.jsonl'), rows('run/triage_inv.jsonl')
def by(tri):
    d = defaultdict(list)
    for r in tri: d[r['tic']].append(r)
    return d
BT, BTI = by(T), by(TI)
cut, null_pass = pipeline.null_cutoffs(list(BTI.values()), CAL)
def above(r): return 'vet' in r and (r['vet'].get('sde') or 0) > cut.get(r['vet'].get('search_mode'), 1e9)
tv = 'periodic_gates_v10 (cutoffs from pipeline.null_cutoffs on this sample)'; runs = []
for inv, srch, B, kind in ((False, S, BT, 'real'), (True, SI, BTI, 'inverted')):
    rec = record.Recorder('tts0226-gaia-few-dip-free-search', tv, os.environ['TT_MODEL'], data_kind=kind, source='searches/TTS-0226', vd=VD)
    for s in srch:
        tic = s['tic']
        if 'error' in s: rec.unmeasured(tic, 'search.screened', s['error']); continue
        rec.screened(tic, len(s.get('peaks', [])), max((p['sde'] for p in s.get('peaks', [])), default=None))
        for r in pipeline.candidate_rows(B.get(tic, [])):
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
                rec.verdict(tic, sid, 'pass' if ok else ('fail' if any(o[1] == 'fail' for o in r['outcomes']) else 'unmeasured'),
                            'passed every cheap gate; deep tests pending' if ok else r['verdict'])
    if inv:
        for r in null_pass: rec.null_survivor(r['tic'], f"P={r['vet']['P']:.5f}d", sde=round(float(r['vet']['sde']), 2), mode=r['vet']['search_mode'])
    print(kind, rec.flush()); runs.append(rec.run.run_id)
json.dump(runs, open('../data/verdict_runs.json', 'w'))
