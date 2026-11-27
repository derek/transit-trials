"""Vet + gate every search peak above SDE 12 with the toolkit's periodic_gates_v6 (same code for the
brightening run and the dip null). usage: python3 hb_triage.py in1.jsonl,in2.jsonl out.jsonl bright|dip k/n"""
import sys, json, os, traceback
sys.path.insert(0, '/home/user/transit-trial/tools')
from transit import pipeline
import gates
cal = gates.load('periodic_gates', 6)
ins, out, mode = sys.argv[1].split(','), sys.argv[2], sys.argv[3]
k, n = map(int, sys.argv[4].split('/'))
recs = [json.loads(l) for f in ins for l in open(f)]
recs = sorted(recs, key=lambda r: r['tic'])[k::n]
# cost cap (same for real and null): per star, the 2 strongest peaks of each score type that are above
# the frozen periodic_gates_v6 cutoff (a peak below it can never pass G0_stat)
FROZEN = {'semi': 12.0, 'coherent': 14.86}
for r in recs:
    if 'peaks' in r:
        keep = []
        for m in FROZEN:
            keep += sorted([p for p in r['peaks'] if p['mode'] == m and p['sde'] > FROZEN[m]], key=lambda p: -p['sde'])[:2]
        r['peaks_all'] = len(r['peaks']); r['peaks'] = keep
done = {json.loads(l)['tic'] for l in open(out)} if os.path.exists(out) else set()
kn = dict(known_periods=[], tce_periods=[])
with open(out, 'a') as fh:
    for r in recs:
        if r['tic'] in done: continue
        try:
            rows = pipeline.triage_star(r, cal, invert=(mode == 'bright'), sde_floor=12.0, kn=kn)
        except Exception as e:
            rows = [dict(tic=r['tic'], error=f'{type(e).__name__}: {e}', tb=traceback.format_exc()[-500:], verdict='UNMEASURED')]
        fh.write(json.dumps(dict(tic=r['tic'], mode=mode, rows=rows), default=float) + '\n'); fh.flush()
