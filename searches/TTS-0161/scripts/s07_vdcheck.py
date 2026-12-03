import sys; sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd, pandas as pd
s=pd.read_csv('sample.csv'); t=[int(x) for x in s.tic.dropna()]
T=vd.table(); T=T[T.star_id.astype(str).isin([str(x) for x in t]+[f'TIC {x}' for x in t])]
T.to_csv('prior_verdicts.csv',index=False)
print(len(T)); print(T.groupby(['star_id','test','outcome']).size().to_string())
