"""Q-0144: deep tests (no TRICERATOPS yet) on TIC 408249197 at Gaia's period 4.2949 d."""
import sys, json
sys.path.insert(0,'/home/user/transit-trials/tools')
import gates
from transit import pipeline
from transit.outcome import jsonable
tic=408249197
cal=gates.load('periodic_gates',11); dcal=gates.load('deep_tests',17)
rec=[r for r in map(json.loads,open('search.jsonl')) if r['tic']==tic and not r['invert']][0]
rows=pipeline.triage_star(rec,cal,invert=False,sde_floor=8.0)
for r in rows: print(r['vet']['P'], [ (g if isinstance(g,str) else str(g)[:80]) for g in r.get('gates',[])][:3] if False else '')
sel=[r for r in pipeline.candidate_rows(rows) if abs(r['vet']['P']-4.2949)<0.01]
print(len(sel))
r=sel[0]
checks,det=pipeline.deep_periodic(tic,r['vet'],dcal,run_triceratops=False)
json.dump(jsonable(dict(checks=checks,details=det)),open('data/deep_408249197.json','w'),indent=1,default=str)
for c in checks: print(c.test,c.outcome,str(c.value)[:40],'|',str(c.reason)[:220])
print('OVERALL',pipeline.overall(checks,dcal))
