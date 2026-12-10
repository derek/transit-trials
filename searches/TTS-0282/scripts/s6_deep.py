"""Deep tests (no TRICERATOPS, runbook rule 5) on the one signal above the upside-down cutoff. python3 s6_deep.py TIC"""
import sys, os, json
sys.path.insert(0, '/home/user/transit-trials/tools')
import hunt_kit as hk, gates
from transit import pipeline, data
from transit.outcome import jsonable
tic = int(sys.argv[1]); D = '../data'
cal = gates.load('periodic_gates', 11)
dcal = gates.load('deep_tests', int(sys.argv[2]) if len(sys.argv) > 2 else 12)
rec = [json.loads(l) for l in open(f'{D}/search.jsonl') if json.loads(l)['tic'] == tic][0]
with hk.loader_for_pipeline(None):
    rows = pipeline.triage_star(rec, cal, invert=False, sde_floor=8.0)
    for r in pipeline.candidate_rows(rows):
        if abs(r['vet']['P'] - 0.8179) < 0.01:
            checks, det = pipeline.deep_periodic(tic, r['vet'], dcal, run_triceratops=False)
            json.dump(jsonable(dict(checks=checks, details=det)), open(f'{D}/deep_{tic}.json', 'w'), indent=1, default=str)
            for c in checks: print(c)
