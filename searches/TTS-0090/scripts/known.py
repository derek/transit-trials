"""Known answer before the sample: Carousel (TIC 300560295, third star on a ~5.8-yr orbit), timed with the
full-frame code only (its 2-min data ignored). Catalogue P from Prsa+2022 (20.588776 d), primary epoch found by
a phase scan of the full-frame data; eclipse half-width from the round-2 run (0.0453 d)."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0,'/root/work5/scripts'); import etv2 as E, run_star as R
R.OUT='/root/work5/etv_known'
tic=300560295; P=20.588776; half=0.0452953072
d=E.load(tic); t,f=d[0],d[1]
ph=np.linspace(0,1,4000,endpoint=False); x=(t/P)%1; best=(0,None)
for p in ph:
    dp=((x-p+0.5)%1-0.5)*P; inn=np.abs(dp)<0.5*half
    if inn.sum()<10: continue
    dep=1-np.median(f[inn])
    if dep>best[0]: best=(dep,p)
t0=best[1]*P
cat=pd.DataFrame([{'TIC':tic,'Per':P,'BJD0':t0,'Wp-pf':half/(0.55*P),'Wp-2g':np.nan}]).set_index('TIC')
r=R.run(tic,cat=cat); r['sources']={int(k):v for k,v in d[4]['sources'].items()}
json.dump(r,open('/root/work5/known.json','w'),default=float,indent=1)
print({k:r.get(k) for k in ('status','nsec','span','pc_decision','P_used','p_n','p_mederr_min','p_P_sin','p_A_sin','p_ptp','p_score','avg_score')})
