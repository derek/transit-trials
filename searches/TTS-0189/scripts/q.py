import pandas as pd, requests, io, os
S='/home/user/transit-trials/searches/'
fr=[]
for t in ['0170','0172','0173','0174','0175','0176']:
    d=pd.read_csv(S+f'TTS-{t}/data/stars.csv'); d['slice']=t; fr.append(d)
a=pd.concat(fr)
r=pd.read_csv(S+'TTS-0180/data/stars.csv')
a=a.set_index('tic'); r=r.set_index('tic')
for t in r.index:
    if t in a.index and a.loc[t,'cls']=='unmeasured': a.loc[t,'cls']=r.loc[t,'cls']; a.loc[t,'rerun']=1
a=a.reset_index(); a.to_csv('pool.csv',index=False)
print(a.cls.value_counts())
ids=a.source_id_dr4.tolist()
U='https://gea.esac.esa.int/tap-server/tap/sync'
out=[]
for i in range(0,len(ids),300):
    q=f"SELECT source_id,nss_solution_type,period,period_error FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({','.join(map(str,ids[i:i+300]))})"
    x=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=180)
    print(i,x.status_code,x.text[:80].replace('\n',' '))
    out.append(pd.read_csv(io.StringIO(x.text)))
pd.concat(out).to_csv('nss_by_id.csv',index=False)
