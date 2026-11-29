"""TTS-0079 step 6: null cutoffs (pipeline.null_cutoffs on the upside-down rows) and the real signals above them."""
import json, yaml, sys
sys.path.insert(0, '/home/user/transit-trials/tools')
from transit import pipeline
from s04_triage import CAL
T = [json.loads(l) for l in open('triage.jsonl')]
inv = [t['rows'] for t in T if t['invert']]
real = [t for t in T if not t['invert']]
cuts, passers = pipeline.null_cutoffs(inv, CAL)
print('cutoffs', cuts, 'null passers', [(p['tic'], round(p['vet']['P'], 4), round(p['vet']['sde'], 1)) for p in passers])
out = []
for t in real:
    for r in pipeline.candidate_rows(t['rows']):
        others = [o for o in r['outcomes'] if o[0] != 'G0_stat']
        allpass = all(o[1] == 'pass' for o in others)
        above = (r['vet']['sde'] or 0) > cuts[r['vet']['search_mode']]
        fails = [o[0] for o in others if o[1] != 'pass']
        out.append(dict(tic=r['tic'], P=r['vet']['P'], mode=r['vet']['search_mode'], sde=r['vet']['sde'], snr=r['vet']['snr'],
                        depth_ppm=r['vet']['depth_ppm'], dur_h=r['vet']['dur_h'], gates_pass=allpass, above_cut=above,
                        harmonic_after_refine=r.get('harmonic_after_refine'), fails=';'.join(fails)))
import pandas as pd
d = pd.DataFrame(out); d.to_csv('signals.csv', index=False)
print(len(d), 'real signal rows;', int(d.gates_pass.sum()), 'pass gates;', int((d.gates_pass & d.above_cut).sum()), 'also above cut')
print(d[d.gates_pass].sort_values('sde', ascending=False).to_string())
json.dump(dict(cuts=cuts, null_passers=[dict(tic=p['tic'], P=p['vet']['P'], sde=p['vet']['sde'], mode=p['vet']['search_mode']) for p in passers]),
          open('cutoffs.json', 'w'), indent=1)
