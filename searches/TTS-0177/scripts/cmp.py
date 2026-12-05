import pandas as pd, numpy as np, json, glob
R='/home/user/transit-trials/searches/'
s=pd.read_csv('sample.csv'); ids=pd.read_csv('dr4_ids.csv'); s=s.merge(ids[['tic','gid','dm']],on='tic',how='left')
# outer periods from fits
fits={}
for f in glob.glob(R+'TTS-00*/data/fits/*.json')+glob.glob(R+'TTS-0002/*/*.json'):
    try:
        j=json.load(open(f)); fits[int(j['tic'])]=j
    except Exception: pass
print('pairs with an orbit fit',len(fits))
s['P2']=s.tic.map(lambda t: fits.get(t,{}).get('P2')); s['P2cov']=s.tic.map(lambda t: fits.get(t,{}).get('P2_covered'))
tb=pd.read_csv('dr4_nss_two_body_orbit.csv'); print(tb.solution_type.value_counts().to_dict())
m=s.merge(tb,left_on='gid',right_on='source_id',how='inner',suffixes=('','_g'))
m['r_in']=m.period/m.P
def rel(r):
    for k in (0.5,1,2,3,4):
        if abs(r.period/ (r.P*k)-1)<0.02: return f'inner x{k}'
    if pd.notna(r.P2) and abs(r.period/r.P2-1)<0.25: return 'OUTER match'
    return 'other'
m['rel']=m.apply(rel,axis=1)
print(len(m),m.rel.value_counts().to_dict()); 
print(m[m.rel!='inner x1'][['tic','src','P','P2','period','solution_type','significance','rel']].to_string())
m.to_csv('twobody_match.csv',index=False)
