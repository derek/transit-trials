import requests, io, pandas as pd
S='https://simbad.cfa.harvard.edu/simbad/sim-tap/sync'; HEA='https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync'
STARS={53820968:(103.678071,-28.948485),64143368:(106.425322,-27.285894),300560295:(112.915987,-68.133213),
       167208380:(97.308988,-67.419825),55369219:(77.508485,-61.599716),167304040:(98.007507,-67.843945)}
def tap(url,q,fmt='csv'):
    r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT=fmt,QUERY=q),timeout=200); return r.text
for tic,(ra,de) in STARS.items():
    print('==',tic)
    q=f"SELECT b.oid,b.main_id,b.otype,DISTANCE(POINT('ICRS',b.ra,b.dec),POINT('ICRS',{ra},{de}))*3600 AS sep FROM basic AS b WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',{ra},{de},{10/3600}))=1"
    t=pd.read_csv(io.StringIO(tap(S,q))); print(t.to_string(index=False))
    for oid in t.oid:
        ids=pd.read_csv(io.StringIO(tap(S,f"SELECT id FROM ident WHERE oidref={oid}"))); print('   ids:',', '.join(ids.id.astype(str)))
        refs=pd.read_csv(io.StringIO(tap(S,f"SELECT r.bibcode,r.title FROM has_ref AS h JOIN ref AS r ON h.oidbibref=r.oidbib WHERE h.oidref={oid}")))
        print('   refs:',len(refs)); [print('     ',b,str(ti)[:100]) for b,ti in zip(refs.bibcode,refs.title)]
    q=f"SELECT name,ra,dec,variability_type,period,max_mag,min_mag FROM aavsovsx WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{120/3600}))=1"
    print('   VSX within 2\':'); print(tap(HEA,q,'csv')[:1500])
