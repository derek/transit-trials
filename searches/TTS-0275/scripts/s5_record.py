"""TTS-0275 (Q-0021): verdict rows and provenance. Measures only."""
import os, sys, json, collections
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
D = 'searches/TTS-0275/data'
import pandas as pd
src = json.load(open(f'{D}/sources.json')); S = pd.read_csv(f'{D}/sample.csv'); H = set(pd.read_csv(f'{D}/to_hunt.csv').tic)
L = set(pd.read_csv(f'{D}/already_listed.csv').tic)
srch = {json.loads(l)['tic']: json.loads(l) for l in open(f'{D}/search.jsonl')}
run = vd.Run(sample='young-stars-qlp-q0021', code_version='diplo 0.17.2 (hunt, release a58856f) / periodic_gates_v11 / claude-sonnet-5-5',
             threshold_version='periodic_gates_v11', source='searches/TTS-0275/README.md')
n = collections.Counter()
for t in S.tic:
    t = int(t)
    if t in L: continue   # on a published list: not searched
    if not src[str(t)]:
        run.add(t, 'search.sde', 'unmeasured', reason='no TESS sector with a TESS-SPOC or QLP light curve'); n['nolc'] += 1
    elif t not in srch or 'peaks' not in srch[t]:
        run.add(t, 'search.sde', 'unmeasured', reason='QLP light curve unusable: ' + str(srch.get(t, {}).get('error', ''))[:80]); n['err'] += 1
    else:
        run.add(t, 'search.sde', 'unmeasured', reason='searched, no signal passed every test; planted fakes: 5 of 160 found, 0 pass the tests, so a negative says nothing here'); n['searched'] += 1
print(dict(n), len(run.rows), '->', run.flush())
provenance.write('searches/TTS-0275', inputs=[f'{D}/search.jsonl', f'{D}/triage.jsonl', f'{D}/inject_all.jsonl'],
                 calibration=['calibration/periodic_gates_v11.yaml'], extra=dict(sample='young-stars-qlp-q0021'), model='claude-sonnet-5-5')
