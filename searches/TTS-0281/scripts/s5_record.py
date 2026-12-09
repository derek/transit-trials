"""TTS-0281 (Q-0126): verdict rows and provenance. Measures only."""
import os, sys, json, collections
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
D = 'searches/TTS-0281/data'
import pandas as pd
src = json.load(open(f'{D}/sources.json')); S = pd.read_csv(f'{D}/sample.csv'); H = set(pd.read_csv(f'{D}/to_hunt.csv').tic)
L = set(pd.read_csv(f'{D}/already_listed.csv').tic)
srch = {json.loads(l)['tic']: json.loads(l) for l in open(f'{D}/search.jsonl')}
run = vd.Run(sample='giants-few-sector-q0126', code_version='diplo 0.17.2 (hunt, release a58856f) / periodic_gates_v11 / claude-sonnet-5-5',
             threshold_version='periodic_gates_v11', source='searches/TTS-0281/README.md')
n = collections.Counter()
for t in S.tic:
    t = int(t)
    if t in L: continue   # on a published list: not searched
    if not src[str(t)]:
        run.add(t, 'search.sde', 'unmeasured', reason='no TESS sector with a TESS-SPOC or QLP light curve'); n['nolc'] += 1
    elif t not in srch or 'peaks' not in srch[t]:
        run.add(t, 'search.sde', 'unmeasured', reason='QLP light curve unusable: ' + str(srch.get(t, {}).get('error', ''))[:80]); n['err'] += 1
    else:
        run.add(t, 'search.sde', 'unmeasured', reason='searched, no signal passed every test; planted giant fakes (8-15 Re): 46 of 60 reportable; no real giant-sized dip above the cutoff; small planets not measured'); n['searched'] += 1
run.add(417449260, 'vet.leo', 'fail', reason='above the upside-down cutoff (SDE 15.7 vs 14.86) but LEO-Vetter false alarm; TRICERATOPS not run (unmeasured, moot)')
print(dict(n), len(run.rows), '->', run.flush())
provenance.write('searches/TTS-0281', inputs=[f'{D}/search.jsonl', f'{D}/triage.jsonl', f'{D}/inject_all.jsonl', f'{D}/deep_417449260.json'],
                 calibration=['calibration/periodic_gates_v11.yaml'], extra=dict(sample='giants-few-sector-q0126'), model='claude-sonnet-5-5')
