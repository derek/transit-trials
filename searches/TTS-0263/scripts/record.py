"""TTS-0263 (Q-0008): old vs new per signal (periodic_gates_v11, saved peaks), verdict rows, provenance. Measures only."""
import os, sys, csv, re, json
from collections import defaultdict
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
T = defaultdict(list)
for l in open('searches/TTS-0263/data/triage_v11.jsonl'):
    r = json.loads(l); T[r['tic']].append(r)
sig = [x for x in csv.DictReader(open('/mnt/project-files/hourly-searches/reruns/g1oot_only_signals.csv'))
       if re.search(r'TTS-0(126|129|13[0-4]|139|14[26]|149|200)$', x['search'].strip()) and x['tic'] != '178534327']
run = vd.Run(sample='Q-0008-rerun-v11', code_version='diplo 0.17.0 (hunt) / cutoffs periodic_gates_v11 / claude-sonnet-5-5',
             threshold_version='periodic_gates_v11', source='searches/TTS-0263/README.md')
out = []
for x in sig:
    tic = int(x['tic']); P = float(re.search(r'P=([\d.]+)', x['signal_id']).group(1)); best = None
    for r in T.get(tic, []):
        v = r.get('vet') or {}
        if v.get('P') and abs(v['P'] / P - 1) < 0.02 and (best is None or v['sde'] > best['vet']['sde']): best = r
    row = dict(tic=tic, old_search=x['search'].split('/')[-1], old_period=P, old_oot_chi2=round(float(x['value']), 2))
    if best is None:
        why = 'no saved peaks for this star' if tic not in T else 'no peak near the old period'
        run.add(tic, 'vet.oot_chi2', 'unmeasured', signal_id=x['signal_id'], reason='re-run on saved peaks, periodic_gates_v11: ' + why)
        row.update(new_verdict='unmeasured', new_fails='', note=why)
    else:
        bad = [o[0] for o in best['outcomes'] if o[1] != 'pass']
        oot = next((o for o in best['outcomes'] if o[0] == 'G1_oot'), None)
        run.add(tic, 'vet.oot_chi2', 'fail' if oot and oot[1] == 'fail' else 'unmeasured',
                value=oot[2] if oot and isinstance(oot[2], (int, float)) else None, threshold='<3',
                signal_id=x['signal_id'], reason='re-run on saved peaks, periodic_gates_v11: fails ' + ', '.join(bad))
        row.update(new_period=round(best['vet']['P'], 5), new_sde=round(best['vet']['sde'], 1),
                   new_oot_chi2=round(oot[2], 2) if oot and isinstance(oot[2], (int, float)) else '', new_fails=' '.join(bad), new_verdict='fail')
    out.append(row)
keys = sorted({k for r in out for k in r}, key=lambda k: list(out[0]).index(k) if k in out[0] else 99)
w = csv.DictWriter(open('searches/TTS-0263/data/old_vs_new.csv', 'w'), fieldnames=keys); w.writeheader(); w.writerows(out)
print(len(run.rows), 'rows ->', run.flush())
provenance.write('searches/TTS-0263', inputs=['searches/TTS-0263/data/triage_v11.jsonl'],
                 calibration=['calibration/periodic_gates_v11.yaml'], extra=dict(sample='Q-0008-rerun-v11', diplo='0.17.0'), model='claude-sonnet-5-5')
