"""TTS-0120 step 8: every number in the README, recomputed from the run's files (numbers.json, inject_summary.json)."""
import json, math
import pandas as pd
def wilson(k, n, z=1.96):
    if n == 0: return [0, 100]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * max(0, c - h)), round(100 * min(1, c + h))]
C = json.load(open('cutoffs.json')); cuts = C['cuts']
inj = [json.loads(l) for l in open('inject.jsonl')]
by = {}
for d in ('0.003', '0.01', '0.03'):
    rows = [r for r in inj if str(r['depth']) == d and 'error' not in r]
    f = [r for r in rows if r['found']]
    ac = sum(1 for r in f if r['best_sde'] > cuts['coherent']); asm = sum(1 for r in f if r['best_sde'] > cuts['semi'])
    by[d] = dict(n=len(rows), errors=sum(1 for r in inj if str(r['depth']) == d and 'error' in r), floor=len(f), floor_w=wilson(len(f), len(rows)),
                 above_coherent=ac, coh_w=wilson(ac, len(rows)), above_semi=asm, semi_w=wilson(asm, len(rows)))
json.dump(dict(cuts=cuts, by_depth=by, note='found = right period (or x0.5/x2) among peaks above the frozen floor; above cut uses the best matching peak score vs both null cutoffs (upper limits: gates not applied)'),
          open('inject_summary.json', 'w'), indent=1)
R = [json.loads(l) for l in open('search_real.jsonl')]; N = [json.loads(l) for l in open('search_null.jsonl')]
s = pd.read_csv('signals.csv')
T = [json.loads(l) for l in open('triage.jsonl')]
nullpass = C['null_passers']
num = dict(stars_in_sample=len(R), stars_measured=sum('error' not in r for r in R), stars_unmeasured=sum('error' in r for r in R),
           null_measured=sum('error' not in r for r in N), null_cutoffs=cuts,
           null_passers=len(nullpass), null_passer_stars=len({p['tic'] for p in nullpass}),
           real_signal_rows=len(s), real_signal_stars=int(s.tic.nunique()), real_pass_gates=int(s.gates_pass.sum()),
           real_above_cutoff=int((s.gates_pass & s.above_cut).sum()),
           real_above=s[s.gates_pass & s.above_cut].to_dict('records'),
           strongest_below=s[s.gates_pass & ~s.above_cut].sort_values('sde', ascending=False).head(3).to_dict('records'),
           unmeasured=[dict(tic=r['tic'], why=r['error']) for r in R if 'error' in r],
           injections=by)
json.dump(num, open('numbers.json', 'w'), indent=1, default=str); print(json.dumps(num, indent=1, default=str)[:3000])
