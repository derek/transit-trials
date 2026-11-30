import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
df = vd.table()
df = df[df.signal_id.notna() & (df.signal_id!='')]
skip = {'verdict','search.screened'}
oot = df[(df.test=='vet.oot_chi2')]
keys = oot[['run_id','tic','signal_id']].drop_duplicates()
sub = df.merge(keys, on=['run_id','tic','signal_id'])
sub = sub[~sub.test.isin(skip)]
rows=[]
for (run,tic,sig),g in sub.groupby(['run_id','tic','signal_id']):
    o = g[g.test=='vet.oot_chi2'].iloc[-1]
    nonpass = g[(g.outcome!='pass') & (g.outcome!='info') & (g.test!='vet.oot_chi2')]
    rows.append(dict(run_id=run,tic=tic,signal_id=sig,data_kind=o.data_kind,oot=o.outcome,oot_val=o.value,
        others_fail=';'.join(sorted(nonpass[nonpass.outcome=='fail'].test)),
        others_unm=';'.join(sorted(nonpass[nonpass.outcome=='unmeasured'].test)),
        superseded=o.superseded, source=o.source, thr=o.threshold_version, n_tests=len(g)))
R = pd.DataFrame(rows); R.to_csv('oot_signals.csv', index=False)
f = R[R.oot=='fail']
f['cls'] = 'oot+other fail'
f.loc[(f.others_fail=='')&(f.others_unm==''),'cls']='oot only'
f.loc[(f.others_fail=='')&(f.others_unm!=''),'cls']='oot + unmeasured only'
print(f.groupby(['data_kind','cls']).size())
print(f[f.cls=='oot only'].groupby(['data_kind','run_id']).size().to_string())
print(f[(f.data_kind=='real')&(f.cls!='oot only')].others_fail.str.split(';').explode().value_counts().head(20))
one = f[(f.data_kind=='real')&(f.others_fail.str.count(';')==0)&(f.others_fail!='')&(f.others_unm=='')]
print('oot + exactly one other fail, real:', len(one)); print(one.others_fail.value_counts())
