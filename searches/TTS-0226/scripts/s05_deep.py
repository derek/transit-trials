"""DIPLO deep_periodic on one signal that passed every cheap gate, WITHOUT TRICERATOPS (runbook rule 5: unmeasured, queued).
Adapted from TTS-0204/scripts/s11_deep.py: vet record from work/run/triage.jsonl, light curve through tools/hunt_kit.py.
Run from work/: python3 ../scripts/s05_deep.py TIC DEEP_FILE"""
import sys, json, yaml
sys.path.insert(0, '/home/user/transit-trials/tools'); import hunt_kit as hk
from transit import pipeline, paths
from transit.outcome import jsonable
tic, deepf = int(sys.argv[1]), sys.argv[2]
cal = yaml.safe_load(open(paths.cal_path(deepf)))
T = [json.loads(l) for l in open('run/triage.jsonl')]
V = max((r for r in T if r['tic'] == tic and 'outcomes' in r and all(o[1] == 'pass' for o in r['outcomes'])), key=lambda r: r['vet']['sde'])['vet']
out = open(f'../data/deep_{tic}.jsonl', 'w')
def prog(name, checks):
    out.write(json.dumps(jsonable(dict(step=name, checks=[c.__dict__ for c in checks])), default=str) + '\n'); out.flush()
    for c in checks: print(name, c.test, c.outcome, str(c.value)[:50], '|', str(c.reason)[:220], flush=True)
with hk.loader_for_pipeline('data/tesscut_lc'):
    L, src = hk.load(tic, 'data/tesscut_lc')
    checks, det = pipeline.deep_periodic(tic, V, cal, run_triceratops=False, L=L, progress=prog)
out.write(json.dumps(jsonable(dict(step='done', verdict=pipeline.overall(checks, cal), deep_file=deepf, P=V['P'])), default=str) + '\n')
print('DONE', pipeline.overall(checks, cal))
