"""Q-0143: own search at the TOI period + cheap gates + deep tests (no TRICERATOPS) for the five unexplained tilt leads."""
import sys, json
sys.path.insert(0,'/home/user/transit-trials/tools')
import gates
from transit import data, periodic, pipeline
from transit.outcome import jsonable
cal=gates.load('periodic_gates',11); dcal=gates.load('deep_tests',17)
MASK=dict(cal['gates'][0]['cut_by']['cuts'])
LEADS={292221593:5.6494,332314607:5.389,7561203:2.4843,347030355:3.1118,367434266:22.0633}
out={}
for tic,P in LEADS.items():
    res=dict(P_toi=P)
    try:
        L=data.load(tic); st=data.star(tic,gaia=False)
        rec=periodic.search(L,st,invert=False,pmin=0.5,pmax=62.0,mask_above=MASK); rec['tic']=tic
        rows=pipeline.triage_star(rec,cal,invert=False,sde_floor=5.0)
        sel=[r for r in pipeline.candidate_rows(rows) if abs(r['vet']['P']/P-1)<0.01]
        res['n_peaks']=len(rows); res['matched']=len(sel)
        if sel:
            r=sel[0]; res['gate_row']={k:str(v)[:200] for k,v in r.items() if k!='vet'}
            checks,det=pipeline.deep_periodic(tic,r['vet'],dcal,run_triceratops=False,L=L)
            res['checks']=[(c.test,c.outcome,str(c.value)[:30],str(c.reason)[:200]) for c in checks]
            res['overall']=pipeline.overall(checks,dcal)
    except Exception as e:
        res['error']=f'{type(e).__name__}: {e}'[:300]
    out[tic]=res; print(tic,res.get('matched'),res.get('overall'),res.get('error'),flush=True)
    json.dump(jsonable(out),open('data/q0143_deep.json','w'),indent=1,default=str)
