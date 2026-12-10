import sys, json, time
sys.path.insert(0,'/home/user/transit-trials/tools')
import gates
from transit import pipeline
from transit.outcome import jsonable
tic=446886280
cal=gates.load('periodic_gates',11)
dcal=gates.load('deep_tests',16)
rec=[r for r in map(json.loads,open('/tmp/w/rec.jsonl')) if not r['invert']][0]
rows=pipeline.triage_star(rec,cal,invert=False,sde_floor=8.0)
for r in pipeline.candidate_rows(rows):
    print(r['vet']['P'])
    if abs(r['vet']['P']-0.6113)<0.003:
        checks,det=pipeline.deep_periodic(tic,r['vet'],dcal,run_triceratops=False)
        json.dump(jsonable(dict(checks=checks,details=det)),open('/tmp/w/deep.json','w'),indent=1,default=str)
        for c in checks: print(c)
