# Run from the repository root with the pinned DIPLO installed: python3 searches/TTS-0138/scripts/<name>.py
import json, numpy as np
import transit.data as d, transit.periodic as p
tic=138588540
res={}
for src in ['spoc2min','tess-spoc']:
    L=d.load(tic,src)
    t=np.asarray(L['t']); f=np.asarray(L['f']); q=np.asarray(L['q']); s=np.asarray(L['s'])
    ok=np.isfinite(f)&np.isfinite(t)&(q==0)
    rows=[]
    for name,P,T0,dur in [('TOI',29.871853,2458703.408327-2457000,4.696),('DIPLO',29.870544,1703.49844,7.204)]:
        n0=int(np.floor((t.min()-T0)/P)); n1=int(np.ceil((t.max()-T0)/P))
        for n in range(n0,n1+1):
            tc=T0+n*P
            w=dur/24/2
            near=np.abs(t-tc)<1.0
            if near.sum()==0: continue
            inn=ok&(np.abs(t-tc)<w*0.8)
            oot=ok&(np.abs(t-tc)>w*1.3)&(np.abs(t-tc)<w*1.3+0.6)
            # local linear baseline
            if inn.sum()<5 or oot.sum()<20:
                rows.append(dict(eph=name,n=n,tc=round(tc,3),sector=int(np.median(s[near])),n_in=int(inn.sum()),n_oot=int(oot.sum()),flagged_near=int((q[near]!=0).sum()))); continue
            c=np.polyfit(t[oot]-tc,f[oot],1)
            r=f/np.polyval(c,t-tc)
            dep=(1-np.mean(r[inn]))*1e6
            err=np.std(r[oot])*1e6/np.sqrt(inn.sum())
            rows.append(dict(eph=name,n=n,tc=round(tc,3),sector=int(np.median(s[near])),depth_ppm=round(dep,1),err_ppm=round(err,1),n_in=int(inn.sum()),n_oot=int(oot.sum()),flagged_near=int((q[near]!=0).sum()), flagged_in=int(((q!=0)&(np.abs(t-tc)<w)).sum())))
    res[src]=rows
    for r in rows: print(src, r)
json.dump(res,open('searches/TTS-0138/data/per_dip_depths.json','w'),indent=1)
