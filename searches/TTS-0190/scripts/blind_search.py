import sys, json, time, numpy as np
import gates
from transit import pipeline, periodic, data
tic=71670626
out='/mnt/project-files/blind-test/star-TYC-7188-1606-1/stage2'
cal=gates.load('periodic_gates', int(sys.argv[1]))
# known-list cross-match (TOI/CTOI/TCE/NASA planets) deliberately skipped: blind rule. Recorded as not run.
kn=dict(known_periods=[], tce_periods=[])
res={}
for inv in (False, True):
    t=time.time()
    rec=pipeline.search_star(tic, invert=inv)
    rows=pipeline.triage_star(rec, cal, invert=inv, kn=kn)
    res['inverted' if inv else 'real']=dict(rec=rec, rows=rows, secs=time.time()-t)
    print('inv',inv, 'error' in rec and rec['error'], len(rec.get('peaks',[])), 'secs', round(time.time()-t))
    for r in rows:
        v=r.get('vet',{}); print(' P=%.4f sde=%s snr=%s depth_ppm=%s dur_h=%s verdict=%s dup=%s' % (v.get('P',np.nan), v.get('sde'), v.get('snr'), v.get('depth_ppm'), v.get('dur_h'), r.get('verdict'), r.get('dup_of')))
        print('   fails:', [o for o in r.get('outcomes',[]) if o[1]!='pass'][:6])
json.dump(pipeline.jsonable(res), open(out+'/periodic_search.json','w'))
