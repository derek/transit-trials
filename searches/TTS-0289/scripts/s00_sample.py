"""Random 70 of the Culpan+2022 candidate hot subdwarfs at Gaia G 14.5-16 (VizieR Harvard copy), matched to TIC by position."""
import pandas as pd, numpy as np
from astroquery.mast import Catalogs
rows=[l.rstrip('\n').split('\t') for l in open('data/culpan_cand_raw.tsv') if not l.startswith('#') and l.strip()]
h=pd.DataFrame(rows[3:],columns=[c.strip() for c in rows[0]])
for c in h.columns: h[c]=pd.to_numeric(h[c],errors='coerce')
h=h.dropna(subset=['GaiaEDR3']); h['GaiaEDR3']=h['GaiaEDR3'].astype('int64')
print('candidates G14.5-16',len(h)); h.to_csv('data/culpan_cand_g145_16.csv',index=False)
s=h.sample(frac=1,random_state=289).head(90); out=[]
for r in s.itertuples():
    try:
        t=Catalogs.query_region(f"{r._8} {r._9}",radius=0.0015,catalog='Tic').to_pandas()
        t=t[(t.Tmag-r.Gmag).abs()<1.0]
        if len(t)==0: continue
        t=t.iloc[(t.Tmag-r.Gmag).abs().argmin():][:1]
        out.append(dict(tic=int(t.ID.iloc[0]),gaia=r.GaiaEDR3,G=r.Gmag,Tmag=float(t.Tmag.iloc[0]),ra=r._8,dec=r._9))
    except Exception as e: print('fail',r.GaiaEDR3,e)
o=pd.DataFrame(out).drop_duplicates('tic'); o.to_csv('data/sample.csv',index=False); print(len(o))
