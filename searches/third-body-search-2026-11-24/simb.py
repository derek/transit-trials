import requests, pandas as pd, sys
U='https://simbad.cfa.harvard.edu/simbad/sim-tap/sync'
def q(adql):
    r=requests.post(U,data={'request':'doQuery','lang':'adql','format':'csv','query':adql},timeout=120); 
    from io import StringIO; return pd.read_csv(StringIO(r.text))
tics=[int(x) for x in sys.argv[1:]]
cat=pd.read_csv('cvz_targets.csv').drop_duplicates('tess_id').set_index('tess_id')
for t in tics:
    ra,dec=cat.loc[t,'ra'],cat.loc[t,'dec']
    b=q(f"SELECT TOP 3 oid, main_id, otype, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.003))=1 ORDER BY sep")
    if len(b)==0: print(t,'NO SIMBAD'); continue
    oid=b.oid[0]
    ids=q(f"SELECT id FROM ident WHERE oidref={oid}").id.tolist()
    refs=q(f"SELECT r.bibcode FROM has_ref h JOIN ref r ON h.oidbibref=r.oidbib WHERE h.oidref={oid}")
    print(f"TIC {t}: {b.main_id[0]} [{b.otype[0]}] sep={b.sep[0]:.1f}\" nref={len(refs)}")
    print('   ids:', '; '.join(i for i in ids if not i.startswith(('Gaia DR1','Gaia DR2','2MASS','WISE','UCAC','TYC','GSC','PPM','SAO','CPC','HIC','UBV','uvby','TIC'))) )
    print('   refs:', ' '.join(sorted(refs.bibcode.astype(str).tolist(),key=lambda x:x[:4],reverse=True)[:30]))
