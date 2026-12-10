"""TTS-0282: candidates and the upside-down cutoff. python3 s4_analyse.py DATA"""
import sys, os, json, collections
import gates
from transit import pipeline
D = sys.argv[1]
cal = gates.load('periodic_gates', 11)
def rows(f):
    by = collections.defaultdict(list)
    for l in open(f'{D}/{f}'):
        r = json.loads(l); by[r['tic']].append(r)
    return by
real, inv = rows('triage.jsonl'), rows('triage_inv.jsonl')
cut, nulls = pipeline.null_cutoffs(list(inv.values()), cal)
print('cutoffs', cut, 'null survivors', len(nulls))
out = dict(cutoffs=cut, n_null_pass_other=len(nulls), real_pass=[], real_fail_counts=collections.Counter(), n_real_rows=0, n_inv_rows=0)
for t, rs in real.items():
    for r in pipeline.candidate_rows(rs):
        out['n_real_rows'] += 1
        out['real_fail_counts'][r.get('verdict')] += 1
        sde = (r.get('vet') or {}).get('sde'); mode = (r.get('vet') or {}).get('search_mode')
        others = [o for o in r.get('outcomes', []) if o[0] != 'G0_stat' and o[1] != 'pass']
        if not others:
            out['real_pass'].append(dict(tic=t, P=r['vet']['P'], sde=sde, mode=mode, depth_ppm=r['vet']['depth_ppm'], cutoff=cut.get(mode), above=sde > cut.get(mode, 1e9)))
for t, rs in inv.items(): out['n_inv_rows'] += len(pipeline.candidate_rows(rs))
out['real_fail_counts'] = dict(out['real_fail_counts'])
json.dump(out, open(f'{D}/numbers.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
