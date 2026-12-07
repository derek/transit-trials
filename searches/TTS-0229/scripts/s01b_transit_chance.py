import sys, pandas as pd, numpy as np
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts')
import wobble_gates as W
C=pd.read_csv('/mnt/project-files/discovery-gaia-dr4/wobble/dr4_run/candidates_labelled.csv.gz')
O=pd.read_parquet('cand_orbits.parquet')
m=C.merge(O,on=['source_id','solution_type'],suffixes=('','_o'))
m=m[np.abs(m.period_o/m.period-1)<1e-6]
print(len(C),len(m),m.source_id.nunique(), m.a_thiele_innes.notna().sum())
m=m.drop_duplicates('source_id').reset_index(drop=True).copy()
print('campbell rows',m.a_thiele_innes.isna().sum(), m[m.a_thiele_innes.isna()][['inclination','inclination_error','arg_periastron','arg_periastron_error','t_periastron_error']].describe().round(2).to_string())
RJ=0.10045; AU=215.032; n=4000
rows=[]
for r in m.itertuples():
    rs=np.random.default_rng(int(r.source_id)%2**32)
    P=rs.normal(r.period_o,r.period_error,n); ee=r.eccentricity_error if np.isfinite(r.eccentricity_error) and r.eccentricity_error<1e6 else 0   # 1e10 = Gaia's mark for a value held fixed (circular orbit)
    e=np.clip(rs.normal(r.eccentricity,ee,n),0,0.95)
    M1=rs.normal(r.m1,0.1*r.m1,n); R=r.m1 if r.m1<0.6 else r.m1**0.8
    if np.isfinite(r.a_thiele_innes):
        T=[rs.normal(getattr(r,k+'_thiele_innes'),getattr(r,k+'_thiele_innes_error'),n) for k in 'abfg']
        a0,inc,w,_=W.campbell(*T); src='thiele_innes'
    else:
        inc=np.radians(rs.normal(r.inclination,r.inclination_error,n)); w=np.radians(rs.normal(r.arg_periastron,r.arg_periastron_error if r.arg_periastron_error<1e6 else 0,n)); src='campbell'
    d=dict(source_id=r.source_id,R_ms=R,elements_from=src)
    k=RJ/R
    arel=((M1+r.m2_mj/W.MJ_PER_MSUN)*(P/365.25)**2)**(1/3)*AU
    k=RJ/R
    for name,nu in (('A',np.pi/2-w),('B',3*np.pi/2-w)):
        rr=arel*(1-e**2)/(1+e*np.cos(nu)); b=rr*np.cos(inc)/R; tr=np.abs(b)<1+k
        t14=P/np.pi*np.arcsin(np.clip(R/rr*np.sqrt(np.clip((1+k)**2-b**2,0,None)),0,1))*np.sqrt(1-e**2)/(1+e*np.cos(nu))*24
        d['pgeo_'+name]=tr.mean(); d['t14_'+name]=np.median(t14[tr]) if tr.any() else np.nan
    d['inc_sd']=np.degrees(np.std(inc)); d['depth_1rj']=k*k
    rows.append(d)
D=m.merge(pd.DataFrame(rows),on='source_id'); D['pgeo']=D[['pgeo_A','pgeo_B']].max(axis=1); D['pgeo_sum']=D.pgeo_A+D.pgeo_B
D.to_parquet('cand_pgeo.parquet')
s=D[D.pgeo>=0.01]
print('pgeo>=1%:',len(s),' sum pgeo(A+B)',s.pgeo_sum.sum().round(1),'all sum',D.pgeo_sum.sum().round(1))
print(s[['G','period','inc_deg','inc_sd','m2_mj','pgeo','t14_A','depth_1rj','dist_pc']].describe().round(3).to_string())
print(s.search.value_counts().to_dict(), (s.G<13.5).sum(), (s.G<12).sum())
print(s.elements_from.value_counts().to_dict())
