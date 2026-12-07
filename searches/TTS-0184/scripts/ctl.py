import pandas as pd, numpy as np
from astroquery.mast import Catalogs
R='/home/user/transit-trials/searches/TTS-0166/data/'
s=pd.read_csv(R+'sample.csv'); s=s[s.tic.notna()].copy(); s['tic']=s.tic.astype(int)
srch=[json for json in []]
import gzip, json
rows=[json.loads(l) for l in gzip.open(R+'search.jsonl.gz','rt')]
ok=[r['tic'] for r in rows if 'error' not in r and r.get('tic') is not None]
print(len(rows),len(ok), rows[0].keys())
s['measured']=s.tic.isin(ok)
print(s.measured.sum())
matched=set(pd.read_csv(R+'tic_by_gaia_id_parts.csv.gz').iloc[:,0].astype('Int64').dropna().astype(int)) if False else set()
tp=pd.read_csv(R+'tic_by_gaia_id_parts.csv.gz'); print(tp.columns.tolist(), len(tp))
s.to_csv('sample286.csv',index=False)
