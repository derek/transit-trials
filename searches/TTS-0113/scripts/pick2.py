"""Slice 20 (TTS-0113, the last; same as TTS-0112 slice 19): next N stars nearest the south ecliptic pole from TTS-0112 not_yet_searched.csv, re-checked
against the verdicts table (search.screened, real data) at pick time."""
import sys, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
N=int(sys.argv[1])
r=pd.read_csv('not_yet_searched.csv').sort_values('sep')
T=vd.table(); s=T[(T.test=='search.screened')]
if 'data_kind' in s: s=s[s.data_kind=='real']
prior=set(s.tic.astype(int)); r['prior_periodic']=r.ID.astype(int).isin(prior)
print(r.prior_periodic.sum(),'now already screened')
r=r[~r.prior_periodic]
r.head(N).to_csv('sample.csv',index=False); r.iloc[N:].to_csv('not_yet_searched_next.csv',index=False)
print(len(r.head(N)),'picked, sep',r.head(N).sep.min(),'-',r.head(N).sep.max(),';',len(r)-N,'left')
