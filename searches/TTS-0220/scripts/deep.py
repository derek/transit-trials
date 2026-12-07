"""TTS-0220: follow-up Q-0020. Re-vet TTS-0147's stored peak for TIC 230396132 (16.037 d) on the pinned DIPLO with the
newest shipped quick gates (periodic_gates_v10), then run the deep tests (deep_tests_v13) without TRICERATOPS
(hourly runbook rule 5: TRICERATOPS is queued, recorded unmeasured).
  python3 scripts/deep.py  -> data/retriage.json, data/deep.json"""
import gzip, json, sys, time, dataclasses, yaml
import transit, gates
from transit import pipeline, paths
from transit.outcome import jsonable
TIC, P0 = 230396132, 16.0367
src = '../TTS-0147/data/triage.jsonl.gz'
row = next(r for r in map(json.loads, gzip.open(src, 'rt')) if r['tic'] == TIC and abs(r['vet']['P'] / P0 - 1) < 1e-3)
print('toolkit', transit.__version__, 'old verdict', row['verdict'], flush=True)
cal = gates.load('periodic_gates', 10)
new = pipeline.triage_star(dict(tic=TIC, peaks=[row['peak']]), cal)
json.dump(jsonable(dict(source=src, old=row, new=new, gates='periodic_gates_v10')), open('data/retriage.json', 'w'), indent=1, default=str)
for r in new:
    print('RETRIAGE', r['verdict'], [o for o in r['outcomes'] if o[1] != 'pass'], flush=True)
V = new[0]['vet']
cd = yaml.safe_load(open(paths.cal_path('deep_tests_v13.yaml')))
t = time.time()
checks, det = pipeline.deep_periodic(TIC, V, cd, run_triceratops=False,
                                     progress=lambda n, cs: print('STEP', n, round(time.time() - t), [(c.test, c.outcome) for c in cs], flush=True))
out = [dataclasses.asdict(c) for c in checks]
for d in out:
    print('CHECK', d['test'], d['outcome'], str(d['value'])[:40], '|', d['cut'], '|', str(d['reason'])[:250], flush=True)
verdict, why = pipeline.overall(checks, cd)
print('OVERALL', verdict, why, flush=True)
json.dump(jsonable(dict(tic=TIC, toolkit=transit.__version__, cal='deep_tests_v13', V=V, checks=out, details=det,
                        overall=[verdict, why])), open('data/deep.json', 'w'), indent=1, default=str)
print('DONE', flush=True)
