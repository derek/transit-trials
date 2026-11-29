"""Known answers before the sample: Carousel (TIC 300560295) and EBLM J0543-57 (TIC 350480660),
timed with exactly the sweep code (run_star.run), from the full Prsa+2022 rows."""
import sys, json, pandas as pd
sys.path.insert(0,'/root/work3/scripts'); import run_star as R
L=[l for l in open('/root/work3/prsa.tsv') if not l.startswith('#') and l.strip()]
hdr=L[0].rstrip('\n').split('\t'); rows=[l.rstrip('\n').split('\t') for l in L[3:]]
d=pd.DataFrame(rows,columns=hdr); d['TIC']=d.TIC.astype(int)
cat=d.drop_duplicates('TIC').set_index('TIC')
import os; os.environ['ETV_OUT']='/root/work3/etv_known'
R.OUT='/root/work3/etv_known'
out={}
for tic in (300560295,350480660):
    out[tic]=R.run(tic,cat=cat)
json.dump(out,open('/root/work3/known.json','w'),default=float,indent=1)
for k,v in out.items(): print(k,{x:v.get(x) for x in ('status','P_used','pc_decision','p_score','p_sin_amp','p_sin_P','avg_score','nsec','span')})
