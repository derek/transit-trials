import sys,json; sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
T=json.load(open('targets.json'))
for k,v in T.items():
    try:
        secs=lc.sectors_observed(v['tic']); use=secs if len(secs)<=16 else secs[::max(1,len(secs)//16)][:16]
        r=lc.tesscut(v['tic'],sectors=use,size=15,workers=3); print(k,v['tic'],'got',len(r),'of',len(use),sorted(r),flush=True)
    except Exception as e: print(k,'ERR',repr(e)[:200],flush=True)
