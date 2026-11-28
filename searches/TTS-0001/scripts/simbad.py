import requests, pandas as pd, io
S="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
def q(a): 
    r=requests.post(S,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=a),timeout=120); return pd.read_csv(io.StringIO(r.text))
stars={'65538814':(108.318048,-29.532090),'53820968':(103.678071,-28.948485),'64143368':(106.425322,-27.285894),'96795845':(105.054416,-31.383520)}
for k,(ra,de) in stars.items():
    t=q(f"""SELECT b.oid,b.main_id,b.otype,b.nbref,DISTANCE(POINT('ICRS',b.ra,b.dec),POINT('ICRS',{ra},{de}))*3600 AS sep
      FROM basic b WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',{ra},{de},{60/3600}))=1 ORDER BY sep""")
    print(f"\n== TIC {k}"); print(t.to_string(index=False))
    for oid in t.oid[t.sep<5]:
        ids=q(f"SELECT id FROM ident WHERE oidref={oid}"); ot=q(f"SELECT otype FROM otypes WHERE oidref={oid}")
        refs=q(f"SELECT r.bibcode,r.title FROM has_ref h JOIN ref r ON h.oidbibref=r.oidbib WHERE h.oidref={oid}")
        print(' ids:',list(ids.id)); print(' otypes:',list(ot.otype)); print(refs.to_string(index=False))
