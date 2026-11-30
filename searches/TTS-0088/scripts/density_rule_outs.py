import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
df = vd.table()
df = df[df.signal_id.notna() & (df.signal_id!='')]
d = df[(df.test=='stellar.density_match')&(df.outcome=='fail')]
keys = d[['run_id','tic','signal_id']].drop_duplicates()
sub = df.merge(keys,on=['run_id','tic','signal_id'])
rows=[]
for (run,tic,sig),g in sub.groupby(['run_id','tic','signal_id']):
    gg=g[~g.test.isin(['verdict','search.screened'])]
    fails=sorted(set(gg[gg.outcome=='fail'].test)-{'stellar.density_match'})
    v=g[g.test=='verdict']
    rows.append(dict(run_id=run,tic=tic,signal_id=sig,data_kind=g.data_kind.iloc[0],source=g.source.iloc[0],
        other_fails=';'.join(fails), verdict=';'.join(v.outcome.astype(str)), reason=' | '.join(v.reason.fillna('').astype(str))[:150],
        superseded=g.superseded.notna().any()))
R=pd.DataFrame(rows)
R['cls']=R.other_fails.map(lambda s:'density only' if s=='' else ('density + G1_oot' if s=='vet.oot_chi2' else 'density + other'))
R.to_csv('density_fails.csv',index=False)
print(R.groupby(['data_kind','cls']).size())
x=R[(R.cls!='density + other')]
print(x[['data_kind','source','tic','signal_id','cls','verdict','reason','superseded']].to_string())
