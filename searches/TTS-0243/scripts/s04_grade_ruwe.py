"""Grade the step-2 rule (RULE_STEP2_WRITTEN_FIRST.md). python3 -I s04_grade_ruwe.py"""
import pandas as pd, numpy as np, os
from math import sqrt
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
a=pd.read_csv(D+'/data/toi_ruwe.csv'); f=pd.read_csv(D+'/data/toi_fp_ruwe.csv')
t=pd.read_csv('/mnt/project-files/shared-data/lists/exofop_toi/2026-12-07.csv').drop_duplicates('TOI').set_index('TOI')
a['disp']=a.toi.map(t['TFOPWG Disposition']); f['disp']='FP'
res=pd.read_csv(D+'/results.csv'); star=set(res[res.M2_dark_MJ>80].toi)
def wil(k,n,z=1.96):
    if n==0: return (np.nan,np.nan)
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); r=z*sqrt(p*(1-p)/n+z*z/(4*n*n)); return round((c-r)/d,3),round((c+r)/d,3)
pl=a[a.disp.isin(['KP','CP'])&a.ruwe.notna()]
cut=float(np.quantile(pl.ruwe,0.95)); print('planets',len(pl),'cutoff RUWE (95% of planets below)',round(cut,3))
imp=pd.concat([f[f.ruwe.notna()],a[a.toi.isin(star)&a.ruwe.notna()]]).drop_duplicates('toi')
out=[]
for name,g in [('planets KP/CP',pl),('impostors (FP + 46 heavy)',imp),('FP only',f[f.ruwe.notna()]),('heavy-46 only',a[a.toi.isin(star)&a.ruwe.notna()]),('PC/APC candidates',a[a.disp.isin(['PC','APC'])&a.ruwe.notna()])]:
    k=int((g.ruwe>cut).sum()); n=len(g); out.append(dict(group=name,n=n,above_cut=k,share=round(k/n,3) if n else None,range95=wil(k,n)))
r=pd.DataFrame(out); print(r.to_string()); r.to_csv(D+'/ruwe_grade.csv',index=False)
print('median RUWE planets',pl.ruwe.median(),'impostors',imp.ruwe.median())
