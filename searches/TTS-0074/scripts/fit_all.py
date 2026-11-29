import sys, json, os
sys.path.insert(0,'/root/work3/scripts'); import fit_ltte as F
os.makedirs('/root/work3/fits',exist_ok=True)
for t in map(int, open('/root/work3/cands.txt').read().strip().split(',')):
    o=f'/root/work3/fits/{t}.json'
    if os.path.exists(o): continue
    try: r=F.run_raw(t)
    except Exception as e: r={'tic':t,'err':repr(e)[:200]}
    json.dump(r,open(o,'w'),default=float); print('fit',t,flush=True)
print('FITDONE')
