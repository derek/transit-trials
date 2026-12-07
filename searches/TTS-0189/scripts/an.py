import pandas as pd, requests, io, math
a=pd.read_csv('pool.csv'); n=pd.read_csv('nss_by_id.csv')
ids=a.source_id_dr4.tolist(); U='https://gea.esac.esa.int/tap-server/tap/sync'
have=0
for i in range(0,len(ids),300):
    q=f"SELECT source_id FROM gaiadr3.gaia_source WHERE source_id IN ({','.join(map(str,ids[i:i+300]))})"
    have+=len(pd.read_csv(io.StringIO(requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=180).text)))
print('DR4 ids also in DR3 gaia_source:',have,'of',len(ids))
m=a.merge(n,left_on='source_id_dr4',right_on='source_id',how='left')
m['r']=m.period/m.gaia_P
m['same']=(m.r-1).abs()<0.03
m['harm']=m.same|((m.r-2).abs()<0.06)|((m.r-.5).abs()<0.015)
m['hasnss']=m.period.notna()
def w(k,N):
    p=k/N;z=1.96;d=1+z*z/N;c=(p+z*z/2/N)/d;h=z*math.sqrt(p*(1-p)/N+z*z/4/N/N)/d;return f'{k}/{N} = {100*p:.0f}% (95% {100*(c-h):.0f}-{100*(c+h):.0f}%)'
grp={'non-dipping':m.cls=='no dips at Gaia period',
 'dipping (lead+known EB+NASA)':m.cls.isin(['uncatalogued eclipses at Gaia period (lead)','known eclipsing binary','known to NASA (TOI/TCE)']),
 'unmeasured':m.cls=='unmeasured'}
for g,s in grp.items():
    x=m[s]; print(g,'| any DR3 orbit',w(x.hasnss.sum(),len(x)),'| at Gaia P (3%)',w(x.same.sum(),len(x)),'| incl 2x,0.5x',w(x.harm.sum(),len(x)))
x=m[grp['non-dipping']]; print(x[x.hasnss].nss_solution_type.value_counts().to_dict(), x.solution_type.value_counts().to_dict())
print(x[x.hasnss&~x.same][['gaia_P','period','nss_solution_type']].head(8))
for b,(lo,hi) in {'G<13.5':(0,13.5),'13.5-14.2':(13.5,14.2),'>14.2':(14.2,30)}.items():
    y=x[(x.G>=lo)&(x.G<hi)]; print(b,'non-dip same-P',w(y.same.sum(),len(y)))
m.to_csv('merged.csv',index=False)
