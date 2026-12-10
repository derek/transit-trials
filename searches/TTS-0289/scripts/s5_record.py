"""TTS-0289 (Q-0126): verdict rows and provenance. Measures only."""
import os, sys, json, collections
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.append('/home/user/transit-trials/tools'); import provenance
os.chdir('/home/user/transit-trials')
D = 'searches/TTS-0289/data'
import pandas as pd
src = json.load(open(f'{D}/sources.json')); S = pd.read_csv(f'{D}/sample.csv'); H = set(pd.read_csv(f'{D}/to_hunt.csv').tic)
L = set(pd.read_csv(f'{D}/already_listed.csv').tic)
srch = {json.loads(l)['tic']: json.loads(l) for l in open(f'{D}/search.jsonl')}
run = vd.Run(sample='hot-subdwarfs-culpan22-candidates-g145-16-q0031', code_version='diplo 0.17.2 (hunt, release a58856f) / periodic_gates_v11 / claude-sonnet-5-5',
             threshold_version='periodic_gates_v11', source='searches/TTS-0289/README.md')
n = collections.Counter()
for t in S.tic:
    t = int(t)
    if t in L: continue   # on a published list: not searched
    if not src[str(t)]:
        run.add(t, 'search.sde', 'unmeasured', reason='no TESS sector with a TESS-SPOC or light curve'); n['nolc'] += 1
    elif t not in srch or 'peaks' not in srch[t]:
        run.add(t, 'search.sde', 'unmeasured', reason='light curve unusable: ' + str(srch.get(t, {}).get('error', ''))[:80]); n['err'] += 1
    else:
        run.add(t, 'search.sde', 'unmeasured', reason='searched, no signal above the upside-down cutoff; planted giant fakes (8-15 Re): 5 of 30 passed every test, 0 of 17 at Tmag>15.5 (too faint to tell)'); n['searched'] += 1
run.add(437333839, 'search.sde', 'fail', reason='passed every other cheap test (23.09 d, 6.2% deep) but SDE 11.95 is below the upside-down cutoff 12.0; not a candidate; TRICERATOPS not run (unmeasured)')
print(dict(n), len(run.rows), '->', run.flush())
provenance.write('searches/TTS-0289', inputs=[f'{D}/search.jsonl', f'{D}/triage.jsonl', f'{D}/inject_all.jsonl'],
                 calibration=['calibration/periodic_gates_v11.yaml'], extra=dict(sample='hot-subdwarfs-culpan22-candidates-g145-16-q0031'), model='claude-sonnet-5-5')
