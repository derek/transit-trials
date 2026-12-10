"""TTS-0282 (Q-0126): verdict rows and provenance. Measures only."""
import os, sys, json, collections
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
D = 'searches/TTS-0282/data'
import pandas as pd
S = pd.read_csv(f'{D}/sample.csv'); H = set(pd.read_csv(f'{D}/to_hunt.csv').tic)
L = set(pd.read_csv(f'{D}/already_listed.csv').tic)
srch = {json.loads(l)['tic']: json.loads(l) for l in open(f'{D}/search.jsonl')}
run = vd.Run(sample='giants-one-sector-q0126', code_version='diplo 0.17.2 (hunt, release a58856f) / periodic_gates_v11 / claude-sonnet-5-5',
             threshold_version='periodic_gates_v11', source='searches/TTS-0282/README.md')
n = collections.Counter()
for t in S.tic:
    t = int(t)
    if t in L: continue   # on a published list: not searched
    if t not in srch or 'peaks' not in srch[t]:
        run.add(t, 'search.sde', 'unmeasured', reason='TESS-SPOC light curve unusable: ' + str(srch.get(t, {}).get('error', ''))[:80]); n['err'] += 1
    else:
        run.add(t, 'search.sde', 'unmeasured', reason='searched; star has one TESS-SPOC sector, so test G1_seasons (needs 2 seasons) cannot pass: 0 of 60 planted giants passed every cheap test; no signal passed. A negative here is unmeasured, not a pass'); n['searched'] += 1
print(dict(n), len(run.rows), '->', run.flush())
provenance.write('searches/TTS-0282', inputs=[f'{D}/search.jsonl', f'{D}/triage.jsonl', f'{D}/inject_all.jsonl'],
                 calibration=['calibration/periodic_gates_v11.yaml'], extra=dict(sample='giants-one-sector-q0126'), model='claude-sonnet-5-5')
