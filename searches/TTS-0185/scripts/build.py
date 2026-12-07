import glob, numpy as np, pandas as pd, pyarrow.parquet as pq
from multiprocessing import Pool
cols=['source_id','solution_type','ra','dec','period','period_error','parallax','a_thiele_innes','b_thiele_innes','f_thiele_innes','g_thiele_innes','inclination','semi_major_axis','eccentricity']
def one(f):
    t=pq.read_table(f,columns=cols).to_pandas()
    t=t[t.solution_type.isin(['Orbital','AstroSpectroSB1','AstroSpectroSB2'])&(t.period>=0.5)&(t.period<=30)].copy()
    A,B,F,G=[t[c+'_thiele_innes'] for c in 'abfg']
    u=(A*A+B*B+F*F+G*G)/2; v=A*G-B*F
    a0=np.sqrt(u+np.sqrt(np.clip(u*u-v*v,0,None)))
    t['inc_ti']=np.degrees(np.arccos(np.clip(v/a0**2,-1,1)))
    t['inc']=t.inclination.where(t.inclination.notna(),t.inc_ti)
    return t[['source_id','solution_type','ra','dec','period','period_error','parallax','inc','inclination','inc_ti']]
if __name__=='__main__':
    with Pool(4) as p: r=p.map(one,sorted(glob.glob('/tmp/nss/*.parquet')))
    s=pd.concat(r,ignore_index=True); s['di']=(s.inc-90).abs()
    print(len(s), s.solution_type.value_counts().to_dict())
    both=s.dropna(subset=['inclination','inc_ti']); print('TI vs Campbell inc, n',len(both),'median abs diff',(both.inclination-both.inc_ti).abs().median())
    print('edge-on di<2:',(s.di<2).sum(),' di 4-10:',((s.di>=4)&(s.di<=10)).sum())
    s.to_parquet('astro_p30.parquet')
